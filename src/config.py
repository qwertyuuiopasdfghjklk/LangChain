"""
配置管理模块

从 .env 文件读取配置，提供统一的模型实例获取接口。
支持 OpenAI 兼容接口和本地 Ollama 两种模式。
"""

import os
import logging
from pathlib import Path

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# 加载 .env 文件（从项目根目录）
PROJECT_ROOT = Path(__file__).resolve().parent.parent
env_path = PROJECT_ROOT / ".env"
if env_path.exists():
    load_dotenv(env_path, override=True)
    logger.info("已加载配置文件: %s", env_path)
else:
    logger.warning(".env 文件不存在，使用环境变量或默认值")


class Settings:
    """统一配置管理类"""

    def __init__(self):
        # ---- 模型配置 ----
        self.OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
        self.OPENAI_BASE_URL: str = os.getenv(
            "OPENAI_BASE_URL", "https://api.openai.com/v1"
        )
        self.OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")
        self.USE_OLLAMA: bool = os.getenv("USE_OLLAMA", "false").lower() == "true"

        # ---- 通用模型参数 ----
        self.TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0"))
        self.MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "4096"))

        # ---- RAG 检索参数 ----
        self.TOP_K: int = int(os.getenv("TOP_K", "4"))
        self.CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "500"))
        self.CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "50"))

    def print_config(self, hide_key: bool = True):
        """
        打印当前配置（隐藏 API Key）

        Args:
            hide_key: 是否隐藏 API Key，默认 True
        """
        print("=" * 50)
        print("当前配置:")
        print("-" * 50)

        if self.USE_OLLAMA:
            print(f"  模型后端: Ollama (本地)")
            print(f"  模型名称: {self.OLLAMA_MODEL}")
        else:
            print(f"  模型后端: OpenAI 兼容接口")
            api_key_display = (
                self.OPENAI_API_KEY[:8] + "…" + self.OPENAI_API_KEY[-4:]
                if self.OPENAI_API_KEY and hide_key and len(self.OPENAI_API_KEY) > 12
                else "未设置" if not self.OPENAI_API_KEY else "已设置"
            )
            print(f"  API Key: {api_key_display}")
            base_url_display = (
                self.OPENAI_BASE_URL
                if not hide_key
                else self.OPENAI_BASE_URL.replace(self.OPENAI_API_KEY, "***")
                if self.OPENAI_API_KEY and self.OPENAI_API_KEY in self.OPENAI_BASE_URL
                else self.OPENAI_BASE_URL
            )
            print(f"  Base URL: {base_url_display}")
            print(f"  模型名称: {self.OPENAI_MODEL}")

        print(f"  Temperature: {self.TEMPERATURE}")
        print(f"  Max Tokens: {self.MAX_TOKENS}")
        print(f"  Top K: {self.TOP_K}")
        print(f"  Chunk Size: {self.CHUNK_SIZE}")
        print(f"  Chunk Overlap: {self.CHUNK_OVERLAP}")
        print("=" * 50)


# 全局配置实例
settings = Settings()


def get_model(use_ollama: bool = None):
    """
    获取 LangChain 模型实例

    Args:
        use_ollama: 是否使用 Ollama，None 则根据 .env 配置自动选择

    Returns:
        ChatOpenAI 或 ChatOllama 实例
    """
    if use_ollama is None:
        use_ollama = settings.USE_OLLAMA

    if use_ollama:
        return _get_ollama_model()
    else:
        return _get_openai_model()


def _get_openai_model():
    """获取 OpenAI 兼容模型实例"""
    from langchain_openai import ChatOpenAI

    if not settings.OPENAI_API_KEY:
        logger.warning("OPENAI_API_KEY 未设置，尝试使用空 Key（可能失败）")

    logger.info("初始化 OpenAI 模型: %s", settings.OPENAI_MODEL)
    return ChatOpenAI(
        model=settings.OPENAI_MODEL,
        api_key=settings.OPENAI_API_KEY,
        base_url=settings.OPENAI_BASE_URL,
        temperature=settings.TEMPERATURE,
        max_tokens=settings.MAX_TOKENS,
    )


def _get_ollama_model():
    """获取 Ollama 本地模型实例"""
    from langchain_ollama import ChatOllama

    logger.info("初始化 Ollama 模型: %s", settings.OLLAMA_MODEL)
    return ChatOllama(
        model=settings.OLLAMA_MODEL,
        temperature=settings.TEMPERATURE,
        num_predict=settings.MAX_TOKENS,
    )


def get_embeddings(use_ollama: bool = None):
    """
    获取 Embeddings 实例

    Args:
        use_ollama: 是否使用 Ollama embedding

    Returns:
        OpenAIEmbeddings 或 OllamaEmbeddings 实例
    """
    if use_ollama is None:
        use_ollama = settings.USE_OLLAMA

    if use_ollama:
        from langchain_ollama import OllamaEmbeddings

        logger.info("初始化 Ollama Embeddings: %s", settings.OLLAMA_MODEL)
        return OllamaEmbeddings(model=settings.OLLAMA_MODEL)
    else:
        from langchain_openai import OpenAIEmbeddings

        logger.info("初始化 OpenAI Embeddings")
        return OpenAIEmbeddings(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL,
            model="text-embedding-ada-002",
        )
