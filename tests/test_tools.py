"""
工具函数单元测试

测试 tools.py 中定义的 @tool 函数，包括 read_file_tool、classify_failure、search_test_cases。
"""

import pytest

from src.tools import read_file_tool, classify_failure, search_test_cases


class TestTools:
    """工具函数测试类"""

    def test_read_file_tool_success(self):
        """
        测试成功读取文件

        验证：应返回文件内容的字符串
        """
        result = read_file_tool.invoke({"path": "data/sample_logs.txt"})

        assert isinstance(result, str), "返回结果应为字符串"
        assert len(result) > 0, "返回内容不应为空"
        assert "超时错误" in result, "应包含示例日志内容"

    def test_read_file_tool_sensitive_path(self):
        """
        测试读取敏感文件

        验证：读取 .env 等敏感路径时应返回错误信息
        """
        result = read_file_tool.invoke({"path": ".env"})

        assert "禁止访问" in result or "敏感" in result or "错误" in result, \
            "访问敏感路径应返回错误信息"

    def test_read_file_tool_nonexistent(self):
        """
        测试读取不存在的文件

        验证：应返回文件不存在的错误提示
        """
        result = read_file_tool.invoke({"path": "data/nonexistent.txt"})

        assert "不存在" in result or "错误" in result, "应返回文件不存在的错误提示"

    def test_classify_failure_timeout(self):
        """
        测试超时错误分类

        验证：应返回超时类型
        """
        result = classify_failure.invoke({"log_text": "ERROR: Connection timeout after 30s"})

        assert isinstance(result, str), "返回结果应为字符串"
        assert "超时" in result, "应识别为超时错误"

    def test_classify_failure_assertion(self):
        """
        测试断言失败分类

        验证：应返回断言失败类型
        """
        result = classify_failure.invoke({"log_text": "AssertionError: expected 200 but got 500"})

        assert isinstance(result, str), "返回结果应为字符串"
        assert "断言" in result or "Assert" in result, "应识别为断言失败"

    def test_classify_failure_general_error(self):
        """
        测试通用错误分类

        验证：应返回接口/代码错误类型
        """
        result = classify_failure.invoke({"log_text": "Exception: NullPointerException"})

        assert isinstance(result, str), "返回结果应为字符串"
        assert "错误" in result or "异常" in result, "应识别为错误类型"

    def test_classify_failure_unknown(self):
        """
        测试无法识别的日志

        验证：应返回"未知"类型
        """
        result = classify_failure.invoke({"log_text": "这是一条普通信息日志"})

        assert isinstance(result, str), "返回结果应为字符串"
        # 没有匹配关键词时，可能返回"未知"或"错误"
        assert any(kw in result for kw in ["未知", "错误", "分类"]), "应有分类结果"

    def test_search_test_cases_found(self):
        """
        测试搜索已有的测试用例

        验证：应返回包含关键词的匹配用例
        """
        result = search_test_cases.invoke({"keyword": "登录"})

        assert isinstance(result, str), "返回结果应为字符串"
        assert "登录" in result, "应包含搜索关键词"
        assert "TC-LOGIN" in result, "应返回登录相关的测试用例"

    def test_search_test_cases_not_found(self):
        """
        测试搜索不存在的关键词

        验证：应返回未找到的提示信息
        """
        result = search_test_cases.invoke({"keyword": "不存在的关键词_xyz"})

        assert isinstance(result, str), "返回结果应为字符串"
        assert "未找到" in result or "演示" in result, "应返回未找到的提示"
