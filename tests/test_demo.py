
import pytest
import allure

from config.settings import settings


@pytest.mark.login
def test_login():

    print(f"当前测试环境：{settings.env}")
    print(f"接口地址：{settings.base_url}")

    assert settings.env in ["dev", "test", "staging"]


@pytest.mark.goods
def test_goods():

    print(f"当前测试环境：{settings.env}")

    assert True


@pytest.mark.order
def test_order():

    print(f"当前测试环境：{settings.env}")

    assert True
