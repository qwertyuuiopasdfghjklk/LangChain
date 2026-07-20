"""
模型客户端封装模块

提供统一的 ModelClient 类，支持 OpenAI 和 Ollama 两种模型后端，
包含重试机制和 Token 消耗记录。
"""

import logging
import time
from typing import Optional

from src.config import get_model, settings

logger = logging.getLogger(__name__)


class ModelClient:
    """
    统一的模型客户端

    封装 LangChain 模型调用，提供重试机制和 Token 统计。
    支持 invoke 和 stream 两种调用方式。

    Attributes:
        model_name: 当前使用的模型名称
        total_tokens: 累计消耗的 Token 数
        retry_count: 最大重试次数

    Example:
        >>> client = ModelClient()
        >>> response = client.invoke("Hello, how are you?")
        >>> print(response)
    """

    def __init__(self, use_ollama: bool = None, retry_count: int = 3):
        """
        初始化模型客户端

        Args:
            use_ollama: 是否使用 Ollama，None 则自动选择
            retry_count: 调用失败时的最大重试次数，默认 3
        """
        self.use_ollama = use_ollama if use_ollama is not None else settings.USE_OLLAMA
        self.retry_count = retry_count
        self.total_tokens = 0
        self.total_cost = 0.0
        self._init_model()

    def _init_model(self):
        """初始化或切换模型"""
        # 自动检测：如果 API Key 未配置，直接进入 Mock 模式
        if not self.use_ollama:
            api_key = settings.OPENAI_API_KEY
            if not api_key or api_key == "your_api_key_here":
                logger.warning("API Key 未配置，自动使用 Mock 模式（无需外部模型）")
                self.model = None
                self.model_name = "mock"
                return

        try:
            self.model = get_model(use_ollama=self.use_ollama)
            self.model_name = (
                settings.OLLAMA_MODEL
                if self.use_ollama
                else settings.OPENAI_MODEL
            )
            logger.info("模型客户端初始化完成: %s", self.model_name)
        except Exception as e:
            logger.error("模型初始化失败: %s", e)
            logger.warning("将使用 Mock 模式（不依赖外部模型）")
            self.model = None
            self.model_name = "mock"

    def invoke(self, prompt: str) -> str:
        """
        调用模型获取响应（同步方式）

        Args:
            prompt: 输入提示词

        Returns:
            模型响应的文本内容

        Raises:
            RuntimeError: 所有重试都失败时抛出

        Example:
            >>> client = ModelClient()
            >>> result = client.invoke("分析这段日志：ERROR: timeout")
        """
        if self.model is None:
            logger.warning("模型未就绪，返回 Mock 响应")
            return f"[Mock 响应] 收到提示词（{len(prompt)} 字符），模型未配置。"

        last_error = None
        for attempt in range(1, self.retry_count + 1):
            try:
                logger.info("模型调用 (第 %d/%d 次)", attempt, self.retry_count)
                response = self.model.invoke(prompt)

                # 提取文本内容
                if hasattr(response, "content"):
                    content = response.content
                else:
                    content = str(response)

                # 记录 Token 消耗（如果可用）
                if hasattr(response, "usage_metadata"):
                    token_info = response.usage_metadata
                    tokens = token_info.get("total_tokens", 0)
                    self.total_tokens += tokens
                    logger.debug("Token 消耗: %d (累计: %d)", tokens, self.total_tokens)

                logger.info("模型调用成功（长度: %d 字符）", len(content))
                return content

            except Exception as e:
                last_error = e
                logger.warning("模型调用失败 (第 %d 次): %s", attempt, e)
                if attempt < self.retry_count:
                    wait_time = 2 ** attempt
                    logger.info("等待 %d 秒后重试…", wait_time)
                    time.sleep(wait_time)

        error_msg = f"模型调用失败，已重试 {self.retry_count} 次: {last_error}"
        logger.error(error_msg)
        raise RuntimeError(error_msg)

    def stream(self, prompt: str):
        """
        流式调用模型（逐块返回）

        Args:
            prompt: 输入提示词

        Yields:
            模型响应的文本块

        Example:
            >>> client = ModelClient()
            >>> for chunk in client.stream("讲个故事"):
            ...     print(chunk, end="")
        """
        if self.model is None:
            yield "[Mock 流式响应] 模型未配置。"
            return

        try:
            logger.info("流式调用模型: %s", self.model_name)
            for chunk in self.model.stream(prompt):
                if hasattr(chunk, "content"):
                    yield chunk.content
                else:
                    yield str(chunk)
        except Exception as e:
            logger.error("流式调用失败: %s", e)
            yield f"[错误] 流式调用失败: {e}"

    def get_token_summary(self) -> str:
        """
        获取 Token 使用统计摘要

        Returns:
            格式化的统计信息字符串
        """
        return (
            f"模型: {self.model_name}\n"
            f"累计 Token: {self.total_tokens}\n"
            f"后端: {'Ollama (本地)' if self.use_ollama else 'OpenAI 兼容接口'}"
        )
