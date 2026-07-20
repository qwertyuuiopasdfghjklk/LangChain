"""
RAG 知识库问答运行示例

演示如何使用 RAGQA 加载知识库文档并进行问答。
"""

import sys
from pathlib import Path

# 将项目根目录加入 sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import settings
from src.rag_qa import RAGQA


def main():
    """运行 RAG 知识库问答示例"""
    print("=" * 60)
    print("RAGQA - 知识库问答演示")
    print("=" * 60)

    # 打印当前配置
    settings.print_config()

    # 初始化 RAG
    print("\n正在初始化 RAG 问答系统…")
    rag = RAGQA()

    # 加载知识库文档
    kb_files = ["data/knowledge_base.md", "data/test_requirements.md"]
    print(f"正在加载知识库文档: {kb_files}")

    try:
        chunk_count = rag.load_documents(kb_files)
        print(f"[OK] 文档加载完成，共 {chunk_count} 个文档块")
    except Exception as e:
        print(f"\n[失败] 文档加载失败: {e}")
        return

    # 问题列表
    questions = [
        "接口测试规范中，每个接口至少需要几个测试用例？",
        "P0 级别的缺陷怎么定义的？",
        "测试环境有哪些？分别用来做什么？",
        "这道菜的做法是什么？",  # 知识库中没有答案，应拒答
    ]

    for i, question in enumerate(questions, 1):
        print(f"\n" + "-" * 60)
        print(f"[问题 {i}] {question}")
        print("-" * 60)

        try:
            result = rag.ask(question)

            print(f"\n  [回答] {result['answer']}")
            print(f"\n  [来源] {', '.join(result['sources'])}")

            if result["relevant_chunks"]:
                print(f"\n  [相关片段]:")
                for j, chunk in enumerate(result["relevant_chunks"], 1):
                    print(f"    {j}. {chunk[:100]}...")

        except Exception as e:
            print(f"\n  [失败] 问答失败: {e}")

    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
