
import pytest
import httpx


def test_add():
    """测试加法"""
    assert 1 + 1 == 2


def test_string():
    """测试字符串"""
    assert "pytest" in "python pytest"


def test_api():
    """测试 HTTP 接口"""
    response = httpx.get(
        "https://httpbin.org/get",
        timeout=10
    )

    assert response.status_code == 200
    assert response.json()["url"].endswith("/get")


@pytest.mark.parametrize(
    "a,b,expected",
    [
        (1, 2, 3),
        (2, 3, 5),
        (10, 20, 30),
    ]
)
def test_add_parametrize(a, b, expected):
    assert a + b == expected
