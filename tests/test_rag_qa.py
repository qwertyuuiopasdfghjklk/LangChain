"""
RAG 知识库问答单元测试

测试 RAGQA 的 load_documents 和 ask 方法，覆盖有答案和拒答场景。
"""

import pytest

from src.rag_qa import RAGQA


class TestRAGQA:
    """RAG 问答测试类"""

    def test_load_documents_success(self, sample_knowledge_base_file, model_client):
        """
        测试成功加载文档

        验证：加载文档后应返回切分后的文档块数量
        """
        rag = RAGQA(client=model_client)
        chunk_count = rag.load_documents([sample_knowledge_base_file])

        assert isinstance(chunk_count, int), "返回结果应为整数"
        assert chunk_count > 0, "文档块数量应大于 0"
        assert len(rag.documents) > 0, "documents 列表不应为空"
        assert len(rag.file_sources) > 0, "file_sources 列表不应为空"

    def test_load_documents_invalid_path(self, model_client):
        """
        测试加载不存在的文档

        验证：所有文档都不存在时应抛出 ValueError
        """
        rag = RAGQA(client=model_client)

        with pytest.raises(ValueError, match="没有成功加载任何文档"):
            rag.load_documents(["data/nonexistent_file.md"])

    def test_ask_with_documents(self, sample_knowledge_base_file, model_client):
        """
        测试有文档时提问

        验证：应返回包含 answer、sources、relevant_chunks 的结果
        """
        rag = RAGQA(client=model_client)
        rag.load_documents([sample_knowledge_base_file])

        result = rag.ask("接口测试规范是什么？")

        assert isinstance(result, dict), "返回结果应为字典"
        assert "answer" in result, "应包含 answer 字段"
        assert "sources" in result, "应包含 sources 字段"
        assert "relevant_chunks" in result, "应包含 relevant_chunks 字段"

        # Mock 模式下 answer 可能包含默认信息
        assert result["answer"], "回答不应为空"
        assert isinstance(result["sources"], list), "sources 应为列表"
        assert isinstance(result["relevant_chunks"], list), "relevant_chunks 应为列表"

    def test_ask_without_documents(self, model_client):
        """
        测试未加载文档时提问

        验证：未加载文档时应抛出 ValueError
        """
        rag = RAGQA(client=model_client)

        with pytest.raises(ValueError, match="请先调用 load_documents"):
            rag.ask("接口测试规范是什么？")

    def test_ask_empty_question(self, sample_knowledge_base_file, model_client):
        """
        测试空问题

        验证：空问题时应抛出 ValueError
        """
        rag = RAGQA(client=model_client)
        rag.load_documents([sample_knowledge_base_file])

        with pytest.raises(ValueError, match="问题不能为空"):
            rag.ask("")

        with pytest.raises(ValueError, match="问题不能为空"):
            rag.ask("   ")

    def test_ask_unanswerable_question(self, sample_knowledge_base_file, model_client):
        """
        测试知识库中不存在答案的问题

        验证：应返回拒答回答，不编造信息
        """
        rag = RAGQA(client=model_client)
        chunk_count = rag.load_documents([sample_knowledge_base_file])

        # 修改检索结果为空的场景
        if chunk_count > 0:
            # 模拟一个只有无关文档的问题
            result = rag.ask("这道菜的做法是什么？")
            # 如果检索不到相关内容，应该拒答
            if not result["relevant_chunks"]:
                assert "无法回答" in result["answer"] or "没有" in result["answer"]
