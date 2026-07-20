"""
日志分析运行示例

演示如何使用 LogAnalyzer 分析示例日志文件。
"""

import sys
from pathlib import Path

# 将项目根目录加入 sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import settings
from src.log_analyzer import LogAnalyzer


def main():
    """运行日志分析示例"""
    print("=" * 60)
    print("LogAnalyzer - 日志分析演示")
    print("=" * 60)

    # 打印当前配置
    settings.print_config()

    # 初始化分析器
    print("\n正在初始化日志分析器…")
    analyzer = LogAnalyzer()

    # 分析示例日志文件
    log_file = "data/sample_logs.txt"
    print(f"\n正在分析日志文件: {log_file}")

    try:
        result = analyzer.analyze_file(log_file)

        # 打印分析结果
        print("\n" + "=" * 60)
        print("分析结果")
        print("=" * 60)
        print(f"  [错误摘要] {result['error_summary']}")
        print(f"  [失败类型] {result['failure_type']}")
        print(f"  [严重程度] {result['severity']}")
        print()
        print("  [关键证据]:")
        for i, evidence in enumerate(result['evidence'], 1):
            print(f"    {i}. {evidence}")
        print()
        print("  [可能原因]:")
        for i, cause in enumerate(result['possible_causes'], 1):
            print(f"    {i}. {cause}")
        print()
        print("  [建议步骤]:")
        for i, step in enumerate(result['next_steps'], 1):
            print(f"    {i}. {step}")

    except Exception as e:
        print(f"\n[失败] 分析失败: {e}")
        print("\n提示：请检查 .env 中的 API 配置，或设置 USE_OLLAMA=true 使用本地模型。")
        return

    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
