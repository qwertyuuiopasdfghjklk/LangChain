"""
测试用例生成器模块

核心功能：根据需求文档自动生成结构化的功能测试和接口测试用例。
支持两种模式：functional（功能测试）和 api（接口测试）。
"""

import json
import logging
from typing import Optional

from langchain_core.prompts import ChatPromptTemplate

from src.model_client import ModelClient
from src.utils import read_file

logger = logging.getLogger(__name__)


# 功能测试 Prompt
FUNCTIONAL_PROMPT_TEMPLATE = """
你是一个专业的测试用例设计专家。根据下面的需求文档，生成功能测试用例。

## 重要规则（必须遵守）：
1. 只根据需求文本中明确提到的功能生成用例，不要编造不存在的功能
2. 如果需求描述模糊或不明确，在"待确认问题"部分列出
3. 每条测试用例必须可执行、可验证
4. 覆盖正常流程和异常流程
5. 输出语言为中文

## 需求文档：
{requirement}

## 输出格式：
请严格按照以下 Markdown 格式输出（不要包含其他内容）：

## 功能测试用例

| 用例ID | 测试标题 | 前置条件 | 测试步骤 | 预期结果 | 优先级 |
|--------|----------|----------|----------|----------|--------|
| TC-F-001 | 标题 | 条件 | 步骤 | 结果 | P0/P1/P2/P3 |

## 待确认问题

1. 问题1
2. 问题2
"""

# API 测试 Prompt
API_PROMPT_TEMPLATE = """
你是一个专业的 API 测试设计专家。根据下面的需求文档，生成接口测试用例。

## 重要规则（必须遵守）：
1. 只根据需求文本中明确提到的接口生成用例，不要编造不存在的接口
2. 如果接口信息不完整，在"待确认问题"部分列出
3. 每条测试用例必须可执行、可验证
4. 覆盖正常场景和异常场景（参数缺失、类型错误、鉴权失败等）
5. 输出语言为中文

## 需求文档：
{requirement}

## 输出格式：
请严格按照以下 Markdown 格式输出（不要包含其他内容）：

## 接口测试用例

| 用例ID | 场景类型 | 用例标题 | 请求数据 | 预期状态码 | 响应断言 | 优先级 |
|--------|----------|----------|----------|------------|----------|--------|
| TC-API-001 | 正常/异常/边界 | 标题 | 数据 | 200/400/401/500 | 断言 | P0/P1/P2/P3 |

## 待确认问题

1. 问题1
2. 问题2
"""


class TestCaseGenerator:
    """
    测试用例生成器

    根据需求文档自动生成结构化测试用例。
    支持功能测试和接口测试两种模式。

    Attributes:
        client: ModelClient 实例

    Example:
        >>> generator = TestCaseGenerator()
        >>> result = generator.generate("用户登录功能：支持用户名密码登录")
        >>> print(result)
    """

    def __init__(self, client: Optional[ModelClient] = None):
        """
        初始化测试用例生成器

        Args:
            client: ModelClient 实例，不传则自动创建
        """
        self.client = client or ModelClient()

    def generate(self, requirement: str, mode: str = "functional") -> str:
        """
        根据需求文本生成测试用例

        Args:
            requirement: 需求文档文本
            mode: 生成模式
                  - "functional": 功能测试（Markdown 表格）
                  - "api": 接口测试（Markdown 表格）

        Returns:
            Markdown 格式的测试用例文本

        Raises:
            ValueError: 需求文本为空或不支持的模式

        Example:
            >>> gen = TestCaseGenerator()
            >>> tc = gen.generate("用户登录：输入用户名和密码进行登录", mode="functional")
        """
        if not requirement or not requirement.strip():
            raise ValueError("需求文本不能为空")

        if mode not in ("functional", "api"):
            raise ValueError(f"不支持的模式: {mode}，请使用 'functional' 或 'api'")

        # 选择对应的 Prompt 模板
        if mode == "functional":
            prompt_template = FUNCTIONAL_PROMPT_TEMPLATE
            mode_name = "功能测试"
        else:
            prompt_template = API_PROMPT_TEMPLATE
            mode_name = "API 测试"

        logger.info("开始生成%s用例（需求长度: %d 字符）", mode_name, len(requirement))

        # 构建 Prompt
        prompt = ChatPromptTemplate.from_template(prompt_template)
        messages = prompt.format_messages(requirement=requirement)

        # 调用模型
        try:
            response = self.client.invoke(messages[0].content)
            logger.info("用例生成完成（输出长度: %d 字符）", len(response))
            return response
        except Exception as e:
            logger.error("用例生成失败: %s", e)
            return self._fallback_generate(requirement, mode)

    def _fallback_generate(self, requirement: str, mode: str) -> str:
        """
        模型调用失败时的兜底生成

        Args:
            requirement: 需求文本
            mode: 生成模式

        Returns:
            基于模板的简单测试用例
        """
        logger.warning("使用兜底方案生成测试用例")
        if mode == "functional":
            return (
                "## 功能测试用例（兜底方案）\n\n"
                "| 用例ID | 测试标题 | 前置条件 | 测试步骤 | 预期结果 | 优先级 |\n"
                "|--------|----------|----------|----------|----------|--------|\n"
                "| TC-F-001 | 验证基本功能 | 系统正常运行 | 1. 执行测试 | 功能正常 | P1 |\n\n"
                "## 待确认问题\n\n"
                "1. 模型调用失败，请检查 API 配置\n"
                "2. 建议重新生成更详细的测试用例\n"
            )
        else:
            return (
                "## API 测试用例（兜底方案）\n\n"
                "| 用例ID | 场景类型 | 用例标题 | 请求数据 | 预期状态码 | 响应断言 | 优先级 |\n"
                "|--------|----------|----------|----------|------------|----------|--------|\n"
                "| TC-API-001 | 正常 | 验证基本功能 | {} | 200 | 响应成功 | P1 |\n\n"
                "## 待确认问题\n\n"
                "1. 模型调用失败，请检查 API 配置\n"
                "2. 建议补充接口文档后重新生成\n"
            )

    def generate_from_file(self, file_path: str, mode: str = "functional") -> str:
        """
        从需求文档文件生成测试用例

        Args:
            file_path: 需求文档路径（相对项目根目录）
            mode: 生成模式

        Returns:
            Markdown 格式的测试用例
        """
        requirement = read_file(file_path)
        return self.generate(requirement, mode)
