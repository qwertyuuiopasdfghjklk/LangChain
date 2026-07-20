"""
测试用例生成器单元测试

测试 TestCaseGenerator 的 generate 方法，覆盖功能测试和 API 测试两种模式。
"""

import pytest

from src.test_case_generator import TestCaseGenerator


class TestCaseGeneratorTest:
    """测试用例生成器测试类"""

    def test_generate_functional_mode(self, model_client):
        """
        测试功能模式生成

        验证：功能模式应生成 Markdown 表格格式的测试用例
        """
        requirement = "用户登录功能：用户输入用户名和密码进行登录，支持记住密码功能"
        generator = TestCaseGenerator(client=model_client)
        result = generator.generate(requirement, mode="functional")

        assert isinstance(result, str), "返回结果应为字符串"
        assert len(result) > 0, "返回结果不应为空"

        # Mock 模式下返回兜底方案，应包含"测试用例"字样
        assert "测试用例" in result or "Mock" in result, "应包含测试用例相关文本"

    def test_generate_api_mode(self, model_client):
        """
        测试 API 模式生成

        验证：API 模式应生成包含接口测试表格的 Markdown
        """
        requirement = (
            "创建订单接口：POST /api/v1/orders，"
            "请求参数：user_id(必填)、product_id(必填)、quantity(必填)，"
            "返回：订单ID、状态、总金额"
        )
        generator = TestCaseGenerator(client=model_client)
        result = generator.generate(requirement, mode="api")

        assert isinstance(result, str), "返回结果应为字符串"
        assert len(result) > 0, "返回结果不应为空"

    def test_generate_empty_requirement(self, model_client):
        """
        测试空需求文本

        验证：空需求应抛出 ValueError
        """
        generator = TestCaseGenerator(client=model_client)

        with pytest.raises(ValueError, match="需求文本不能为空"):
            generator.generate("")

    def test_generate_invalid_mode(self, model_client):
        """
        测试无效的生成模式

        验证：不支持的模式应抛出 ValueError
        """
        generator = TestCaseGenerator(client=model_client)

        with pytest.raises(ValueError, match="不支持的模式"):
            generator.generate("测试需求", mode="invalid_mode")

    def test_generate_file_not_found(self, model_client):
        """
        测试不存在的需求文档文件

        验证：应抛出 FileNotFoundError
        """
        generator = TestCaseGenerator(client=model_client)

        with pytest.raises(FileNotFoundError):
            generator.generate_from_file("data/nonexistent.md")

    def test_fallback_generate_functional(self, model_client):
        """
        测试功能模式兜底生成

        验证：兜底方案应返回基本的 Markdown 表格结构
        """
        generator = TestCaseGenerator(client=model_client)
        result = generator._fallback_generate("测试需求", "functional")

        assert "功能测试用例" in result
        assert "| 用例ID |" in result
        assert "待确认问题" in result

    def test_fallback_generate_api(self, model_client):
        """
        测试 API 模式兜底生成

        验证：兜底方案应返回基本的 API 测试表格
        """
        generator = TestCaseGenerator(client=model_client)
        result = generator._fallback_generate("测试需求", "api")

        assert "API 测试用例" in result
        assert "| 用例ID |" in result
        assert "预期状态码" in result
