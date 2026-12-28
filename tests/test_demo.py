
import allure
import pytest
import httpx


@allure.epic("自动化测试平台")
@allure.feature("基础功能测试")
class TestDemo:

    @allure.story("加法计算")
    @allure.title("验证两个整数相加")
    @allure.severity(allure.severity_level.NORMAL)
    def test_add(self):
        with allure.step("执行加法计算"):
            result = 1 + 1

        with allure.step("验证计算结果"):
            assert result == 2

    @allure.story("字符串处理")
    @allure.title("验证字符串包含关系")
    def test_string(self):
        assert "pytest" in "python pytest"

    @allure.story("HTTP 接口")
    @allure.title("验证 HTTP GET 接口")
    def test_api(self):
        with allure.step("发送 GET 请求"):
            response = httpx.get(
                "https://httpbin.org/get",
                timeout=10
            )

        with allure.step("验证响应状态"):
            assert response.status_code == 200

        with allure.step("验证响应数据"):
            assert response.json()["url"].endswith("/get")

    @allure.story("参数化测试")
    @allure.title("验证加法：{a} + {b} = {expected}")
    @pytest.mark.parametrize(
        "a,b,expected",
        [
            (1, 2, 3),
            (2, 3, 5),
            (10, 20, 30),
        ]
    )
    def test_add_parametrize(self, a, b, expected):
        assert a + b == expected
