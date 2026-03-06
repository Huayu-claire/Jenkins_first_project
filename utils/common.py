import requests
import hashlib
import logging

# 配置日志（可选，面试时可提日志记录）
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def send_request(method, url, headers=None, data=None):
    """
    封装接口请求函数（统一处理异常、日志）
    :param method: 请求方法（GET/POST）
    :param url: 请求地址
    :param headers: 请求头
    :param data: 请求体
    :return: 响应对象/None
    """
    try:
        if method.upper() == "GET":
            res = requests.get(url, headers=headers, params=data, timeout=10)
        elif method.upper() == "POST":
            res = requests.post(url, headers=headers, json=data, timeout=10)
        else:
            logging.error(f"不支持的请求方法：{method}")
            return None
        res.raise_for_status()  # 抛出HTTP状态码异常（4xx/5xx）
        logging.info(f"接口请求成功：{url}，响应状态码：{res.status_code}")
        return res
    except requests.exceptions.RequestException as e:
        logging.error(f"接口请求失败：{url}，异常信息：{e}")
        return None

def generate_pay_sign(data, secret):
    """
    模拟跨境支付接口签名生成（面试重点：鉴权/签名）
    :param data: 请求参数
    :param secret: 签名密钥
    :return: 签名字符串
    """
    # 排序参数（签名规范）
    sorted_data = sorted(data.items())
    # 拼接参数+密钥
    sign_str = "".join([f"{k}{v}" for k, v in sorted_data]) + secret
    # MD5加密生成签名
    sign = hashlib.md5(sign_str.encode()).hexdigest()
    return sign