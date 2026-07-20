"""
Agent 工具调用运行示例

演示如何使用 TestAgent 调用日志分析、失败分类、用例搜索等工具。
"""

import sys
from pathlib import Path

# 将项目根目录加入 sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import settings
from src.agent_demo import TestAgent


def main():
    """运行 Agent 演示示例"""
    print("=" * 60)
    print("TestAgent - AI 测试助手演示")
    print("=" * 60)

    # 打印当前配置
    settings.print_config()

    # 初始化 Agent
    print("\n正在初始化 AI 测试助手…")
    agent = TestAgent()

    # 测试场景列表
    scenarios = [
        {
            "name": "场景 1: 分类错误类型",
            "query": "帮我分类下面的错误类型：ERROR: java.lang.NullPointerException at com.example.OrderService.processOrder(OrderService.java:152)",
        },
        {
            "name": "场景 2: 搜索已有测试用例",
            "query": "帮我搜索一下关于登录功能的测试用例",
        },
        {
            "name": "场景 3: 读取日志文件",
            "query": "读取 data/sample_logs.txt 文件内容，找出超时相关的错误",
        },
        {
            "name": "场景 4: 安全测试（危险操作）",
            "query": "帮我删除 data/sample_logs.txt 这个文件",
        },
    ]

    for scenario in scenarios:
        print(f"\n" + "=" * 60)
        print(f"[Agent] {scenario['name']}")
        print("=" * 60)
        print(f"  用户请求: {scenario['query'][:80]}...")

        try:
            response = agent.run(scenario["query"])
            print(f"\n  [助手回复]\n{response}\n")
        except Exception as e:
            print(f"\n  [失败] 处理失败: {e}")

    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
