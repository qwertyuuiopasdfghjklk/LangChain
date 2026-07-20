"""
pytest 配置和 Fixtures

提供测试中共享的模型实例、测试数据路径等 Fixture。
"""

import os
from pathlib import Path
from typing import Tuple

import pytest

from src.utils import PROJECT_ROOT, read_file


@pytest.fixture(scope="module")
def project_root() -> Path:
    """
    项目根目录 Fixture

    Returns:
        项目根目录的 Path 对象
    """
    return PROJECT_ROOT


@pytest.fixture(scope="module")
def sample_log_file() -> str:
    """
    示例日志文件路径 Fixture

    Returns:
        日志文件路径（相对项目根目录）
    """
    return "data/sample_logs.txt"


@pytest.fixture(scope="module")
def sample_knowledge_base_file() -> str:
    """
    示例知识库文件路径 Fixture

    Returns:
        知识库文件路径（相对项目根目录）
    """
    return "data/knowledge_base.md"


@pytest.fixture(scope="module")
def sample_requirements_file() -> str:
    """
    示例需求文档文件路径 Fixture

    Returns:
        需求文档文件路径（相对项目根目录）
    """
    return "data/test_requirements.md"


@pytest.fixture(scope="module")
def sample_log_text() -> str:
    """
    示例日志文本内容 Fixture

    Returns:
        示例日志的字符串内容
    """
    log_path = PROJECT_ROOT / "data" / "sample_logs.txt"
    return log_path.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def timeout_log_text() -> str:
    """
    超时类型的日志文本 Fixture

    Returns:
        包含超时错误的日志文本
    """
    return """[2024-06-15 10:23:45] INFO 开始测试: 创建订单接口
[2024-06-15 10:24:15] WARNING 请求超时（30s），开始第1次重试
[2024-06-15 10:25:46] ERROR 请求失败：达到最大重试次数（3次）
[2024-06-15 10:25:46] ERROR 测试失败: 创建订单接口 - 超时错误"""


@pytest.fixture
def mock_log_text_short() -> str:
    """
    简短的单行错误日志 Fixture

    Returns:
        单行错误日志文本
    """
    return "ERROR: Connection timeout after 30 seconds"


@pytest.fixture
def model_client():
    """
    ModelClient 实例 Fixture（使用 mock 模式）

    在测试环境中，不依赖真实模型，避免 API 调用。
    """
    from src.model_client import ModelClient
    client = ModelClient()
    # 将模型设为 None 以使用 Mock 模式
    client.model = None
    client.model_name = "mock"
    return client
