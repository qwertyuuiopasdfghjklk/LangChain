"""
一键运行所有示例

按顺序运行：日志分析 → 测试用例生成 → RAG 问答 → Agent 演示
"""

import sys
from pathlib import Path

# 将项目根目录加入 sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import settings


def print_header(text: str):
    """打印分隔标题"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)


def main():
    """运行所有示例"""
    print("=" * 70)
    print("  LangChain Test Framework - 一键运行所有示例")
    print("=" * 70)

    # 打印配置
    settings.print_config()

    # 1. 日志分析示例
    print_header("示例 1/4: 日志分析 (LogAnalyzer)")
    try:
        from examples.run_log_analyzer import main as run_log_analyzer
        run_log_analyzer()
    except Exception as e:
        print(f"  [失败] 日志分析示例失败: {e}")

    # 2. 测试用例生成示例
    print_header("示例 2/4: 测试用例生成 (TestCaseGenerator)")
    try:
        from examples.run_test_generator import main as run_test_generator
        run_test_generator()
    except Exception as e:
        print(f"  [失败] 测试用例生成示例失败: {e}")

    # 3. RAG 问答示例
    print_header("示例 3/4: 知识库问答 (RAGQA)")
    try:
        from examples.run_rag_qa import main as run_rag_qa
        run_rag_qa()
    except Exception as e:
        print(f"  [失败] RAG 问答示例失败: {e}")

    # 4. Agent 演示示例
    print_header("示例 4/4: AI 测试助手 (TestAgent)")
    try:
        from examples.run_agent import main as run_agent
        run_agent()
    except Exception as e:
        print(f"  [失败] Agent 示例失败: {e}")

    print("\n" + "=" * 70)
    print("  所有示例运行完毕！")
    print("=" * 70)
    print()
    print("如需单独运行某个示例，请使用：")
    print("  python examples/run_log_analyzer.py")
    print("  python examples/run_test_generator.py")
    print("  python examples/run_rag_qa.py")
    print("  python examples/run_agent.py")
    print()
    print("如需运行测试：")
    print("  pytest")
    print("  pytest --cov=src --cov-report=term")


if __name__ == "__main__":
    main()
