"""
测试用例生成运行示例

演示如何使用 TestCaseGenerator 从需求文档生成测试用例。
"""

import sys
from pathlib import Path

# 将项目根目录加入 sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import settings
from src.test_case_generator import TestCaseGenerator


def main():
    """运行测试用例生成示例"""
    print("=" * 60)
    print("TestCaseGenerator - 测试用例生成演示")
    print("=" * 60)

    # 打印当前配置
    settings.print_config()

    # 初始化生成器
    print("\n正在初始化测试用例生成器…")
    generator = TestCaseGenerator()

    # 1. 生成功能测试用例
    print("\n" + "-" * 60)
    print("[场景 1] 从需求文档生成功能测试用例")
    print("-" * 60)

    try:
        functional_tc = generator.generate_from_file(
            "data/test_requirements.md", mode="functional"
        )
        print(functional_tc)
    except Exception as e:
        print(f"\n[失败] 功能测试生成失败: {e}")

    # 2. 生成 API 测试用例
    print("\n" + "-" * 60)
    print("[场景 2] 从需求文档生成 API 测试用例")
    print("-" * 60)

    try:
        api_tc = generator.generate_from_file(
            "data/test_requirements.md", mode="api"
        )
        print(api_tc)
    except Exception as e:
        print(f"\n[失败] API 测试生成失败: {e}")

    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
