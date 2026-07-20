"""
自定义工具函数模块

提供可被 LangChain Agent 调用的测试工具函数。
每个工具使用 @tool 装饰器定义，包含清晰的功能描述和参数说明。
"""

import logging
from pathlib import Path

from langchain_core.tools import tool

from src.utils import PROJECT_ROOT, is_safe_path, read_file

logger = logging.getLogger(__name__)


@tool
def read_file_tool(path: str) -> str:
    """
    安全读取指定文件的内容

    只能读取项目 data/、src/、tests/ 目录下的文件。
    禁止读取 .env、.git、/etc/、~/.ssh/ 等敏感路径。

    Args:
        path: 文件路径（相对项目根目录）

    Returns:
        文件内容的字符串

    Raises:
        ValueError: 路径非法或文件不存在

    Example:
        read_file_tool("data/sample_logs.txt")
    """
    logger.info("工具调用: read_file(path=%s)", path)

    if not is_safe_path(path):
        error_msg = f"错误：禁止访问敏感路径 '{path}'。只能访问 data/、src/、tests/ 目录下的文件。"
        logger.warning(error_msg)
        return error_msg

    try:
        content = read_file(path)
        # 截断过长内容
        if len(content) > 5000:
            content = content[:5000] + f"\n\n…（内容过长，已截断至 5000 字符，原文共 {len(content)} 字符）"
        return content
    except FileNotFoundError:
        return f"错误：文件不存在: {path}"
    except Exception as e:
        return f"错误：读取文件失败: {e}"


@tool
def classify_failure(log_text: str) -> str:
    """
    快速分类测试失败的根因类型

    根据日志文本中的关键词，快速判断失败类型。
    支持：超时错误、断言失败、接口错误、环境问题、未知。

    Args:
        log_text: 日志文本内容（支持多行）

    Returns:
        分类结果字符串，包含失败类型和简要说明

    Example:
        classify_failure("ERROR: Connection timeout after 30s")
    """
    logger.info("工具调用: classify_failure(长度=%d 字符)", len(log_text))

    text_lower = log_text.lower()

    # 基于关键词的快速分类
    if any(kw in text_lower for kw in ["timeout", "超时", "timed out", "connection timed"]):
        return (
            "【分类结果】超时错误\n"
            "置信度: 高\n"
            "说明: 日志包含超时相关关键词，可能是网络延迟或服务响应缓慢导致。\n"
            "建议: 检查网络连接和超时配置。"
        )

    if any(kw in text_lower for kw in ["assert", "断言", "assertion", "expected", "预期"]):
        return (
            "【分类结果】断言失败\n"
            "置信度: 高\n"
            "说明: 日志包含断言相关关键词，测试结果与预期不符。\n"
            "建议: 检查测试数据和预期值设置。"
        )

    if any(kw in text_lower for kw in ["error", "exception", "错误", "异常", "fail", "失败"]):
        return (
            "【分类结果】接口/代码错误\n"
            "置信度: 中\n"
            "说明: 日志包含错误或异常相关关键词，可能是代码缺陷或接口异常。\n"
            "建议: 查看详细错误堆栈定位具体问题。"
        )

    if any(kw in text_lower for kw in ["connect", "拒绝", "refused", "database", "数据库", "环境"]):
        return (
            "【分类结果】环境问题\n"
            "置信度: 中\n"
            "说明: 日志包含环境或连接相关关键词，可能是测试环境配置问题。\n"
            "建议: 检查测试环境状态和依赖服务。"
        )

    return (
        "【分类结果】未知\n"
        "置信度: 低\n"
        "说明: 未能从日志中识别出明确的失败类型。\n"
        "建议: 使用 LogAnalyzer 进行详细分析。"
    )


@tool
def search_test_cases(keyword: str) -> str:
    """
    搜索已有测试用例（模拟）

    模拟从测试用例库中搜索与关键词相关的已有测试用例。
    返回示例数据供参考。

    Args:
        keyword: 搜索关键词，如 "登录"、"支付"、"超时"

    Returns:
        匹配的测试用例列表（Markdown 格式）

    Example:
        search_test_cases("登录")
    """
    logger.info("工具调用: search_test_cases(keyword=%s)", keyword)

    # 模拟测试用例库数据
    mock_cases = {
        "登录": [
            "TC-LOGIN-001 | 正常登录 | 输入正确的用户名和密码 | 登录成功，跳转首页",
            "TC-LOGIN-002 | 密码错误 | 输入错误密码 | 提示'密码错误'，不跳转",
            "TC-LOGIN-003 | 用户名不存在 | 输入未注册的用户名 | 提示'用户不存在'",
            "TC-LOGIN-004 | 空输入 | 不输入用户名和密码 | 提示'请输入用户名和密码'",
        ],
        "支付": [
            "TC-PAY-001 | 余额充足支付 | 余额充足的用户发起支付 | 支付成功",
            "TC-PAY-002 | 余额不足支付 | 余额不足的用户发起支付 | 支付失败，提示余额不足",
            "TC-PAY-003 | 支付超时 | 支付网关响应超时 | 支付状态标记为待确认",
        ],
        "超时": [
            "TC-TIMEOUT-001 | 接口超时重试 | 接口调用超时后自动重试 | 重试3次后返回超时错误",
            "TC-TIMEOUT-002 | 数据库连接超时 | 数据库连接超时 | 返回友好错误提示",
        ],
        "订单": [
            "TC-ORDER-001 | 创建订单 | 正常参数创建订单 | 订单创建成功",
            "TC-ORDER-002 | 重复订单 | 重复提交相同订单 | 提示订单已存在",
        ],
        "用户": [
            "TC-USER-001 | 用户注册 | 新用户注册 | 注册成功",
            "TC-USER-002 | 重复注册 | 已存在的用户名注册 | 提示用户名已存在",
        ],
    }

    # 查找匹配
    results = []
    for kw, cases in mock_cases.items():
        if kw in keyword or keyword in kw:
            results.extend(cases)

    if results:
        output = f"## 搜索关键词: {keyword}\n\n"
        output += "| 用例ID | 测试标题 | 测试步骤 | 预期结果 |\n"
        output += "|--------|----------|----------|----------|\n"
        for case in results:
            parts = case.split(" | ")
            if len(parts) >= 4:
                output += f"| {parts[0].strip()} | {parts[1].strip()} | {parts[2].strip()} | {parts[3].strip()} |\n"
            else:
                output += f"| {case} | | | |\n"
        output += f"\n> 共找到 {len(results)} 条匹配用例（演示数据）\n"
        return output
    else:
        return (
            f"## 搜索关键词: {keyword}\n\n"
            "未找到匹配的测试用例。\n\n"
            "> 提示：当前为演示模式，仅支持以下关键词：登录、支付、超时、订单、用户\n"
            "> 建议使用 TestCaseGenerator 生成新的测试用例"
        )
