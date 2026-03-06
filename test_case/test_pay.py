import pytest
import yaml
import allure
import sys
import os
import logging

# 核心修复：添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.common import send_request, generate_pay_sign

# 读取配置文件（测试环境）
with open("./config/config.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)["test"]
BASE_URL = config["base_url"]
API_KEY = config["api_key"]
SECRET = config["secret"]


# ========== Fixture：前后置操作（面试重点：Pytest核心功能） ==========
@pytest.fixture(scope="module")
def pay_token():
    """
    前置：模拟登录获取支付接口token（所有用例复用）
    后置：模拟清理测试订单数据
    """
    # 前置操作：调用登录接口获取token（用公开接口模拟）
    login_url = f"{BASE_URL}/posts/1"
    res = send_request("GET", login_url)
    token = res.json()["id"] if res else "test_token_123"
    yield token  # 返回token给用例

    # 后置操作：模拟清理测试订单
    logging.info("测试完成，清理跨境支付测试订单数据")


# ========== 测试用例（贴合跨境支付场景） ==========
@allure.feature("跨境支付核心模块")
@allure.story("USD币种正常支付")
@allure.title("测试100USD跨境支付成功场景")
@allure.severity(allure.severity_level.CRITICAL)  # 优先级：核心
def test_usd_pay_success(pay_token):
    """测试USD币种正常支付场景（核心用例）"""
    with allure.step("步骤1：构造支付请求参数"):
        pay_url = f"{BASE_URL}/posts"
        # 构造支付参数
        pay_data = {
            "amount": 100,  # 支付金额
            "currency": "USD",  # 支付币种
            "merchant_id": "M001",  # 商户ID
            "order_id": "PAY20260304001"  # 订单号
        }
        # 生成签名（模拟跨境支付鉴权）
        pay_data["sign"] = generate_pay_sign(pay_data, SECRET)

        # 构造请求头（含token+api_key）
        headers = {
            "Authorization": f"Bearer {pay_token}",
            "api_key": API_KEY,
            "Content-Type": "application/json"
        }

    with allure.step("步骤2：发送支付接口请求"):
        res = send_request("POST", pay_url, headers=headers, data=pay_data)

    with allure.step("步骤3：断言支付结果"):
        assert res is not None, "支付接口请求失败"
        assert res.status_code == 201, f"支付失败，响应状态码：{res.status_code}"
        # 断言返回的币种和金额（模拟）
        res_data = res.json()
        assert res_data.get("currency") == "USD", f"币种错误，预期USD，实际{res_data.get('currency')}"
        assert res_data.get("amount") == 100, f"金额错误，预期100，实际{res_data.get('amount')}"


@allure.feature("跨境支付核心模块")
@allure.story("多币种/多金额支付测试")
@allure.title("参数化测试不同支付场景")
@pytest.mark.parametrize("amount, currency, expected_code", [
    (200, "EUR", 201),  # 正常场景：200EUR
    (0, "USD", 201),  # 边界场景：金额为0
    (500, "GBP", 201),  # 正常场景：500GBP
])
def test_multi_pay_scenarios(pay_token, amount, currency, expected_code):
    """参数化测试多币种/多金额支付场景（面试重点：参数化）"""
    pay_url = f"{BASE_URL}/posts"
    pay_data = {
        "amount": amount,
        "currency": currency,
        "merchant_id": "M001",
        "order_id": f"PAY20260304{amount}"
    }
    pay_data["sign"] = generate_pay_sign(pay_data, SECRET)

    headers = {
        "Authorization": f"Bearer {pay_token}",
        "api_key": API_KEY
    }

    res = send_request("POST", pay_url, headers=headers, data=pay_data)
    assert res is not None
    assert res.status_code == expected_code, f"{currency}币种{amount}金额支付失败"
    assert res.json().get("currency") == currency