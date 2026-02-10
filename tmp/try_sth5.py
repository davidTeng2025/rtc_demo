"""
3.1 地址（POST）：
测试：https://testcrmqyh.hotwater.com.cn:8096/api/iotai/service/list
生产：https://service.aosmith.com.cn:6094/api/iotai/service/list
3.2 请求头参数（Header）
参数名	类型	必填	说明	示例值
appId	string	是	应用 ID	iotai
timestamp	long	是	毫秒级时间戳	1735689600000
nonce	string	是	随机字符串（长度建议 16 位）	abc123def4567890
sign	string	是	SHA256签名字符串	27f8455b66cca581114ddaa5478c7fef2509ec222c8e37d284820fa20b121877

"""

import requests
import time
import hashlib
import random
import string


def generate_nonce(length=16):
    """生成指定长度的随机字符串"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


def generate_sign(params, secret_key):
    """
    生成SHA256签名字符串
    params: 参与签名的参数字典
    secret_key: 密钥
    """
    # 按参数名升序排列
    sorted_params = sorted(params.items())
    # 拼接参数
    query_string = '&'.join([f"{k}={v}" for k, v in sorted_params if v is not None])
    # 添加密钥
    sign_string = query_string + secret_key
    # 生成SHA256签名
    return hashlib.sha256(sign_string.encode('utf-8')).hexdigest()


def fetch_service_list(env='test', app_id='iotai', secret_key='', payload=None):
    """
    拉取服务安维保服务列表
    
    Args:
        env (str): 环境，'test' 或 'prod'
        app_id (str): 应用ID
        secret_key (str): 密钥，用于生成签名
        payload (dict): 请求体数据
        
    Returns:
        dict: API响应结果
    """
    # 设置请求地址
    if env == 'test':
        url = "https://testcrmqyh.hotwater.com.cn:8096/api/iotai/service/list"
    else:
        url = "https://service.aosmith.com.cn:6094/api/iotai/service/list"
    
    # 生成请求头参数
    timestamp = int(time.time() * 1000)  # 毫秒级时间戳
    nonce = generate_nonce()  # 随机字符串
    
    # 准备签名参数
    sign_params = {
        "appId": app_id,
        "timestamp": timestamp,
        "nonce": nonce
    }
    
    # 生成签名
    sign = generate_sign(sign_params, secret_key)
    
    # 设置请求头
    headers = {
        "appId": app_id,
        "timestamp": str(timestamp),
        "nonce": nonce,
        "sign": sign,
        "Content-Type": "application/json"
    }
    
    try:
        # 发送POST请求
        response = requests.post(url, headers=headers, json=payload or {})
        response.raise_for_status()  # 抛出HTTP错误
        
        # 返回JSON响应
        return response.json()
        
    except requests.exceptions.RequestException as e:
        print(f"请求失败: {e}")
        return {"error": str(e)}
    except ValueError as e:
        print(f"响应解析失败: {e}")
        return {"error": "Invalid JSON response"}


# 使用示例
if __name__ == "__main__":
    # 测试环境调用示例
    result = fetch_service_list(
        env='test',
        app_id='iotai',
        secret_key='your_secret_key_here',  # 替换为实际密钥
        payload={}  # 根据API要求提供请求体数据
    )
    print(result)
