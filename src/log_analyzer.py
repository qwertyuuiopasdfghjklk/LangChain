"""
日志分析器模块

核心功能：分析错误日志，识别失败类型、严重程度，提供根因分析和修复建议。
使用结构化输出确保结果格式统一。
"""

import json
import logging
from typing import List, Optional

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from pydantic import BaseModel, Field

from src.model_client import ModelClient
from src.utils import read_file, extract_log_sections, safe_truncate

logger = logging.getLogger(__name__)


class LogAnalysisResult(BaseModel):
    """
    日志分析结果的 Pydantic 模型

    用于结构化输出，确保分析结果格式统一。
    """
    error_summary: str = Field(description="一句话总结错误原因")
    failure_type: str = Field(
        description="失败类型：超时/断言失败/接口错误/环境问题/未知"
    )
    evidence: List[str] = Field(description="关键证据日志行（2-3条）")
    possible_causes: List[str] = Field(description="可能的失败原因（2-3条）")
    next_steps: List[str] = Field(description="下一步排查步骤（2-3条）")
    severity: str = Field(description="严重程度：高/中/低")


# Prompt 模板
ANALYSIS_PROMPT_TEMPLATE = """
你是一个专业的测试日志分析专家。你的任务是分析下面的测试日志，找出失败原因。

## 重要规则（必须遵守）：
1. 只基于日志中实际出现的错误信息进行分析
2. 不要编造日志中没有的错误类型或原因
3. 如果信息不足，请在分析中明确指出
4. 每条结论都必须有日志中的证据支持
5. 分析结果必须是中文

## 日志内容：
{log_text}

## 输出格式要求：
请严格按照以下 JSON 格式输出分析结果（不要包含其他内容）：

{{
    "error_summary": "一句话总结错误原因",
    "failure_type": "超时/断言失败/接口错误/环境问题/未知",
    "evidence": ["关键日志行1", "关键日志行2"],
    "possible_causes": ["原因1", "原因2"],
    "next_steps": ["排查步骤1", "排查步骤2"],
    "severity": "高/中/低"
}}
"""


class LogAnalyzer:
    """
    日志分析器

    分析测试日志，输出结构化分析结果，包括错误摘要、失败类型、严重程度等。

    Attributes:
        client: ModelClient 实例

    Example:
        >>> analyzer = LogAnalyzer()
        >>> log_text = "ERROR: Connection timeout after 30s"
        >>> result = analyzer.analyze(log_text)
        >>> print(result["error_summary"])
    """

    def __init__(self, client: Optional[ModelClient] = None):
        """
        初始化日志分析器

        Args:
            client: ModelClient 实例，不传则自动创建
        """
        self.client = client or ModelClient()
        self.prompt = ChatPromptTemplate.from_template(ANALYSIS_PROMPT_TEMPLATE)

    def analyze(self, log_text: str) -> dict:
        """
        分析日志文本

        Args:
            log_text: 原始日志文本，支持多行

        Returns:
            包含分析结果的字典：
            {
                "error_summary": "一句话总结",
                "failure_type": "超时/断言失败/接口错误/环境问题/未知",
                "evidence": ["关键日志行1", "关键日志行2"],
                "possible_causes": ["原因1", "原因2"],
                "next_steps": ["排查步骤1", "排查步骤2"],
                "severity": "高/中/低"
            }

        Raises:
            ValueError: 日志文本为空

        Example:
            >>> analyzer = LogAnalyzer()
            >>> result = analyzer.analyze("ERROR: timeout after 30s")
        """
        # 输入校验
        if not log_text or not log_text.strip():
            raise ValueError("日志文本不能为空")

        # 预处理：截断过长日志
        log_lines = extract_log_sections(log_text)
        processed_log = "\n".join(log_lines)
        logger.info("待分析日志行数: %d", len(log_lines))

        # 构建 Prompt
        messages = self.prompt.format_messages(log_text=processed_log)
        logger.debug("Prompt 长度: %d 字符", len(processed_log))

        # 调用模型
        try:
            response = self.client.invoke(messages[0].content)
            return self._parse_response(response)
        except Exception as e:
            logger.error("日志分析失败: %s", e)
            return self._fallback_analysis(log_text)

    def _parse_response(self, response: str) -> dict:
        """
        解析模型返回的 JSON 响应

        Args:
            response: 模型返回的 JSON 字符串

        Returns:
            解析后的结构化结果字典
        """
        # 尝试提取 JSON（模型可能包含多余文本）
        try:
            # 查找 JSON 起始位置
            json_start = response.find("{")
            json_end = response.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                result = json.loads(json_str)
            else:
                result = json.loads(response)
        except (json.JSONDecodeError, ValueError) as e:
            logger.warning("JSON 解析失败，使用默认结构: %s", e)
            return {
                "error_summary": safe_truncate(response, 200),
                "failure_type": "未知",
                "evidence": ["无法解析模型输出"],
                "possible_causes": ["模型输出格式异常"],
                "next_steps": ["检查模型响应", "重试分析"],
                "severity": "中",
            }

        # 补充缺失字段
        default = {
            "error_summary": "分析完成",
            "failure_type": "未知",
            "evidence": [],
            "possible_causes": [],
            "next_steps": [],
            "severity": "中",
        }
        for key in default:
            if key not in result:
                result[key] = default[key]
                logger.warning("补充缺失字段: %s", key)

        return result

    def _fallback_analysis(self, log_text: str) -> dict:
        """
        模型调用失败时的兜底分析

        使用基于规则的方法做简单分类。

        Args:
            log_text: 原始日志文本

        Returns:
            兜底分析结果
        """
        text_lower = log_text.lower()
        result = {
            "error_summary": "模型分析失败，使用规则兜底分析",
            "failure_type": "未知",
            "evidence": [],
            "possible_causes": ["模型调用异常"],
            "next_steps": ["检查网络连接", "检查 API Key 配置"],
            "severity": "中",
        }

        # 基于关键词的简单分类
        if "timeout" in text_lower or "超时" in text_lower:
            result["failure_type"] = "超时"
            result["error_summary"] = "日志中包含超时错误"
            result["possible_causes"] = ["网络延迟过高", "服务响应缓慢"]
            result["next_steps"] = ["检查网络连接", "增加超时时间设置"]
        elif "assert" in text_lower or "断言" in text_lower:
            result["failure_type"] = "断言失败"
            result["error_summary"] = "日志中包含断言失败"
            result["possible_causes"] = ["预期结果与实际不符", "测试数据错误"]
            result["next_steps"] = ["检查测试数据", "验证预期结果"]
        elif "error" in text_lower or "exception" in text_lower:
            result["failure_type"] = "接口错误"
            result["error_summary"] = "日志中包含接口调用异常"
            result["possible_causes"] = ["接口返回异常", "参数错误"]
            result["next_steps"] = ["检查接口文档", "验证请求参数"]

        return result

    def analyze_file(self, file_path: str) -> dict:
        """
        分析日志文件

        Args:
            file_path: 日志文件路径（相对项目根目录）

        Returns:
            与 analyze() 相同的分析结果字典
        """
        log_text = read_file(file_path)
        return self.analyze(log_text)
