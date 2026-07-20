"""
RAG 知识库问答模块

核心功能：基于本地文档构建知识库，实现检索增强生成（RAG）问答。
支持加载多个文档、向量检索、结合上下文回答。
"""

import logging
from pathlib import Path
from typing import List, Optional

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS

from src.config import settings, get_embeddings
from src.model_client import ModelClient
from src.utils import read_file, safe_truncate

logger = logging.getLogger(__name__)


# RAG 问答 Prompt
RAG_PROMPT_TEMPLATE = """
你是一个知识库问答助手。请根据提供的参考文档回答用户的问题。

## 重要规则（必须遵守）：
1. 只基于参考文档中的内容回答
2. 如果参考文档中没有相关信息，请明确回答"根据现有知识库无法回答该问题"
3. 不要编造或猜测答案
4. 引用来源时标注对应的文档名称
5. 回答必须是中文

## 参考文档：
{context}

## 用户问题：
{question}

## 回答：
"""


class RAGQA:
    """
    RAG 知识库问答系统

    支持加载文档、构建向量索引、检索并回答问题。

    Attributes:
        client: ModelClient 实例
        vector_store: FAISS 向量存储
        embeddings: 文本嵌入模型
        documents: 已加载的文档列表

    Example:
        >>> rag = RAGQA()
        >>> rag.load_documents(["data/knowledge_base.md"])
        >>> result = rag.ask("接口测试规范是什么？")
        >>> print(result["answer"])
    """

    def __init__(self, client: Optional[ModelClient] = None):
        """
        初始化 RAG 问答系统

        Args:
            client: ModelClient 实例，不传则自动创建
        """
        self.client = client or ModelClient()
        self.vector_store = None
        self.documents: List[Document] = []
        self.file_sources: List[str] = []

        # 初始化 Embeddings（带超时检测）
        self.embeddings = self._init_embeddings()

        # 初始化文本切分器
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            separators=["\n## ", "\n### ", "\n\n", "\n", "。", "！", "？", " ", ""],
        )

        # Prompt 模板
        self.prompt = ChatPromptTemplate.from_template(RAG_PROMPT_TEMPLATE)

    def _init_embeddings(self):
        """初始化 Embeddings，失败时返回 None 并自动降级为关键词检索"""
        if not settings.USE_OLLAMA:
            api_key = settings.OPENAI_API_KEY
            if not api_key or api_key == "your_api_key_here":
                logger.warning("API Key 未配置，跳过 Embeddings 初始化，使用关键词检索")
                return None

        try:
            import socket
            socket.setdefaulttimeout(5)
            embeddings = get_embeddings()
            logger.info("Embeddings 初始化成功")
            socket.setdefaulttimeout(None)
            return embeddings
        except Exception as e:
            logger.warning("Embeddings 初始化失败，使用关键词检索: %s", e)
            return None

    def load_documents(self, file_paths: List[str]) -> int:
        """
        加载文档并构建向量索引

        Args:
            file_paths: 文档路径列表（相对项目根目录或绝对路径）

        Returns:
            成功加载的文档块数量

        Raises:
            ValueError: 没有有效的文档可加载

        Example:
            >>> rag = RAGQA()
            >>> count = rag.load_documents(["data/knowledge_base.md", "data/test_requirements.md"])
            >>> print(f"已加载 {count} 个文档块")
        """
        all_docs = []
        self.file_sources = []

        for file_path in file_paths:
            try:
                content = read_file(file_path)
                source_name = Path(file_path).name
                self.file_sources.append(source_name)
                logger.info("加载文档: %s (%d 字符)", source_name, len(content))
                all_docs.append(Document(page_content=content, metadata={"source": source_name}))
            except (FileNotFoundError, ValueError) as e:
                logger.warning("跳过文档 %s: %s", file_path, e)

        if not all_docs:
            raise ValueError("没有成功加载任何文档，请检查文件路径")

        # 切分文档
        split_docs = self.text_splitter.split_documents(all_docs)
        logger.info("文档切分完成: %d 个文档 → %d 个文档块", len(all_docs), len(split_docs))
        self.documents = split_docs

        # 构建向量索引
        if self.embeddings:
            try:
                import socket
                socket.setdefaulttimeout(10)
                self.vector_store = FAISS.from_documents(split_docs, self.embeddings)
                socket.setdefaulttimeout(None)
                logger.info("向量索引构建完成（%d 个向量）", len(split_docs))
            except Exception as e:
                socket.setdefaulttimeout(None)
                logger.error("向量索引构建失败: %s", e)
                self.vector_store = None
        else:
            logger.warning("Embeddings 不可用，跳过向量索引构建")
            self.vector_store = None

        return len(split_docs)

    def ask(self, question: str) -> dict:
        """
        回答问题

        Args:
            question: 用户问题

        Returns:
            包含回答、来源和相关片段的字典：
            {
                "answer": "回答内容",
                "sources": ["来源文档1", "来源文档2"],
                "relevant_chunks": ["相关片段1", "相关片段2"]
            }

        Raises:
            ValueError: 问题为空或未加载文档

        Example:
            >>> rag = RAGQA()
            >>> rag.load_documents(["data/knowledge_base.md"])
            >>> result = rag.ask("测试流程是什么？")
        """
        if not question or not question.strip():
            raise ValueError("问题不能为空")

        if not self.documents:
            raise ValueError("请先调用 load_documents() 加载知识库文档")

        # 检索相关文档
        relevant_chunks = self._retrieve(question)
        if not relevant_chunks:
            logger.warning("未检索到相关文档")
            return {
                "answer": "根据现有知识库无法回答该问题，未找到相关文档内容。",
                "sources": [],
                "relevant_chunks": [],
            }

        # 构建上下文
        context = "\n\n---\n\n".join(
            f"[来源: {chunk.metadata.get('source', '未知')}]\n{chunk.page_content}"
            for chunk in relevant_chunks
        )

        # 提取来源列表
        sources = list(set(
            chunk.metadata.get("source", "未知") for chunk in relevant_chunks
        ))

        # 生成回答
        messages = self.prompt.format_messages(context=context, question=question)
        try:
            answer = self.client.invoke(messages[0].content)
            logger.info("问答完成（回答长度: %d 字符）", len(answer))
        except Exception as e:
            logger.error("问答调用失败: %s", e)
            answer = "根据现有知识库无法回答该问题（模型调用异常）。"

        return {
            "answer": answer,
            "sources": sources,
            "relevant_chunks": [
                safe_truncate(chunk.page_content, 300) for chunk in relevant_chunks
            ],
        }

    def _retrieve(self, question: str, k: int = None) -> List[Document]:
        """
        检索相关文档块

        Args:
            question: 问题文本
            k: 返回的文档块数量，默认使用配置的 TOP_K

        Returns:
            相关文档块列表
        """
        if k is None:
            k = settings.TOP_K

        if self.vector_store:
            try:
                return self.vector_store.similarity_search(question, k=k)
            except Exception as e:
                logger.error("向量检索失败: %s", e)
                # 降级：基于关键词的简单检索
                return self._keyword_search(question, k)
        else:
            return self._keyword_search(question, k)

    def _keyword_search(self, question: str, k: int) -> List[Document]:
        """
        基于关键词的简单检索（向量检索不可用时的降级方案）

        Args:
            question: 问题文本
            k: 返回的文档块数量

        Returns:
            相关文档块列表
        """
        logger.info("使用关键词检索（降级方案）")
        keywords = set(question.lower().split())

        scored_docs = []
        for doc in self.documents:
            text = doc.page_content.lower()
            score = sum(1 for keyword in keywords if keyword in text)
            if score > 0:
                scored_docs.append((score, doc))

        scored_docs.sort(key=lambda x: x[0], reverse=True)
        return [doc for _, doc in scored_docs[:k]]
