"""
Agent 工具调用演示模块

演示如何使用 LangChain Agent 调用自定义测试工具。
包含安全边界示例：危险操作需要人工确认。
"""

import logging
from typing import Optional

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

from src.config import get_model, settings
from src.model_client import ModelClient
from src.tools import read_file_tool, classify_failure, search_test_cases

logger = logging.getLogger(__name__)


# Agent 系统提示词
AGENT_SYSTEM_PROMPT = """你是一个 AI 测试助手，可以帮助测试人员完成以下任务：
1. 读取和分析日志文件
2. 分类测试失败原因
3. 搜索已有的测试用例
4. 回答测试相关的问题

## 重要规则（安全约束）：
1. 不要执行任何写入、删除或修改文件的操作
2. 不要执行系统命令
3. 不要读取 .env、/etc/ 等敏感文件
4. 如果用户要求危险操作，请明确拒绝并要求人工确认
5. 所有操作必须有日志记录

## 工作流程：
1. 理解用户请求
2. 选择合适的工具处理
3. 汇总结果并给出建议"""


class TestAgent:
    """
    测试 AI Agent

    封装 LangChain Agent，集成日志分析、失败分类、用例搜索等工具。

    Attributes:
        agent_executor: LangChain AgentExecutor 实例
        tools: 绑定的工具列表

    Example:
        >>> agent = TestAgent()
        >>> result = agent.run("分析 data/sample_logs.txt 中的错误")
        >>> print(result)
    """

    def __init__(self, client: Optional[ModelClient] = None):
        """
        初始化测试 Agent

        Args:
            client: ModelClient 实例，不传则自动创建
        """
        self.client = client or ModelClient()
        self.tools = [read_file_tool, classify_failure, search_test_cases]
        self._init_agent()

    def _init_agent(self):
        """初始化 LangChain Agent"""
        try:
            llm = get_model(use_ollama=self.client.use_ollama)

            self.graph = create_agent(
                model=llm,
                tools=self.tools,
                system_prompt=AGENT_SYSTEM_PROMPT,
                debug=False,
            )
            logger.info("Agent 初始化完成（工具数: %d）", len(self.tools))

        except Exception as e:
            logger.error("Agent 初始化失败: %s", e)
            logger.warning("将使用简化模式（不依赖 Agent 框架）")
            self.graph = None

    def run(self, query: str) -> str:
        """
        运行 Agent 处理用户请求

        Args:
            query: 用户请求文本

        Returns:
            Agent 处理结果

        Raises:
            ValueError: 请求文本为空

        Example:
            >>> agent = TestAgent()
            >>> response = agent.run("帮我分类这段日志的错误类型：ERROR: timeout")
        """
        if not query or not query.strip():
            raise ValueError("请求文本不能为空")

        # 安全检查：识别危险操作
        dangerous_keywords = ["删除", "删除", "写入", "修改", "执行命令", "rm ", "del "]
        for kw in dangerous_keywords:
            if kw in query.lower():
                logger.warning("检测到危险操作请求: %s", query)
                return (
                    f"[安全警告] 检测到可能危险的操作 '{kw}'。\n\n"
                    f"请求内容：{query}\n\n"
                    f"根据安全策略，所有写入、删除和命令执行操作必须经过人工确认。\n"
                    f"请人工确认是否执行此操作。"
                )

        logger.info("Agent 开始处理: %s", query[:100])

        if self.graph is None:
            return self._fallback_run(query)

        try:
            result = self.graph.invoke({"messages": [HumanMessage(content=query)]})
            last_msg = result["messages"][-1]
            response = last_msg.content if hasattr(last_msg, "content") else str(last_msg)
            logger.info("Agent 处理完成（输出长度: %d 字符）", len(response))
            return response
        except Exception as e:
            logger.error("Agent 执行失败: %s", e)
            return f"Agent 执行失败: {e}\n请尝试使用其他方法（如直接调用 LogAnalyzer 或 TestCaseGenerator）。"

    def _fallback_run(self, query: str) -> str:
        """
        Agent 不可用时的兜底处理

        Args:
            query: 用户请求

        Returns:
            简化的处理结果
        """
        logger.info("使用兜底模式处理请求")

        # 根据关键词选择工具
        if "classify" in query.lower() or "分类" in query:
            return classify_failure.invoke({"log_text": query})
        elif "search" in query.lower() or "搜索" in query or "查找" in query:
            for kw in ["登录", "支付", "订单", "用户", "超时"]:
                if kw in query:
                    return search_test_cases.invoke({"keyword": kw})
            return search_test_cases.invoke({"keyword": query})
        elif "read" in query.lower() or "读取" in query or "文件" in query:
            return (
                "请使用 read_file_tool 并指定文件路径来读取文件。\n"
                "例如：读取 data/sample_logs.txt 的内容"
            )
        else:
            return (
                f"收到请求: {query}\n\n"
                f"当前 Agent 不可用，请尝试以下方法：\n"
                f"1. 直接调用 LogAnalyzer.analyze() 分析日志\n"
                f"2. 直接调用 TestCaseGenerator.generate() 生成用例\n"
                f"3. 直接调用 RAGQA.ask() 进行问答\n"
                f"4. 检查 .env 中的 API 配置是否正确"
            )
