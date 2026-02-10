#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
外部API客户端实现

该模块实现了与外部API的交互功能，包括：
1. 构造符合要求的HTTP请求头
2. 对请求参数进行AES加密
3. 发送POST请求并处理响应
"""

import requests
import uuid
import json
import base64

# 检查是否安装了加密库
try:
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import pad
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False
    print("警告: 未安装pycryptodome库，无法进行AES加密")

# API配置
HOST = "https://external-api2405.iwxapi.com"
PATH = "/external/topic/index"
APPCODE = "你的AppCode"  # 请替换为你自己的AppCode


def aes_encrypt(data, key):
    """
    使用AES加密数据
    
    注意: 此实现假设使用AES-128-CBC模式，具体实现可能需要根据API文档调整
    
    Args:
        data (dict): 要加密的数据
        key (str): 加密密钥
        
    Returns:
        str: 加密后的数据（base64编码）
    """
    if not CRYPTO_AVAILABLE:
        raise RuntimeError("加密功能不可用，请安装pycryptodome库")
        
    # 将数据转换为JSON字符串
    json_data = json.dumps(data, ensure_ascii=False)
    
    # 确保密钥长度为16字节(AES-128)、24字节(AES-192)或32字节(AES-256)
    key_bytes = key.encode('utf-8')
    if len(key_bytes) < 16:
        key_bytes = key_bytes.ljust(16, b'\0')
    elif 16 < len(key_bytes) < 24:
        key_bytes = key_bytes.ljust(24, b'\0')
    elif 24 < len(key_bytes) < 32:
        key_bytes = key_bytes.ljust(32, b'\0')
    elif len(key_bytes) > 32:
        key_bytes = key_bytes[:32]
    
    # 初始化AES加密器（CBC模式需要IV）
    # 注意：在生产环境中，IV应该是随机的且与密文一起传输
    iv = b'0123456789abcdef'  # 16字节IV
    cipher = AES.new(key_bytes, AES.MODE_CBC, iv)
    
    # 对数据进行PKCS7填充并加密
    padded_data = pad(json_data.encode('utf-8'), AES.block_size)
    encrypted_data = cipher.encrypt(padded_data)
    
    # 返回base64编码的结果
    return base64.b64encode(encrypted_data).decode('utf-8')


def call_api(city_name=None, country_name=None, block=None, model=None, 
             model_case_limit=None, sort=None, aes_key=None):
    """
    调用外部API接口
    
    参数说明：
    :param city_name: 城市（不模糊匹配）如：南京市
    :param country_name: 区县（不模糊匹配）如：鼓楼区
    :param block: 小区（模糊匹配）
    :param model: 型号（最多10个）
    :param model_case_limit: 限制条数（默认10条）
    :param sort: 排序（0 默认按口碑排序，1 浏览降序，2 浏览升序，
                         3 分享降序，4 分享升序，5 收藏降序，6 收藏升序）
    :param aes_key: AES加密密钥（如果提供则对参数加密）
    :return: API响应结果
    """
    
    # 构造请求参数
    params = {}
    if city_name:
        params['city_name'] = city_name
    if country_name:
        params['country_name'] = country_name
    if block:
        params['block'] = block
    if model:
        # 如果model是列表，转换为字符串
        if isinstance(model, list):
            params['model'] = ','.join(model)
        else:
            params['model'] = model
    if model_case_limit:
        params['model_case_limit'] = model_case_limit
    if sort is not None:
        params['sort'] = sort
    
    # 准备请求头
    headers = {
        "Authorization": f"APPCODE {APPCODE}",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "X-Ca-Nonce": str(uuid.uuid4())  # 每次请求生成唯一的随机字符串
    }
    
    # 准备请求体
    body = {}
    
    # 如果提供了AES密钥，则对参数进行加密
    if aes_key:
        try:
            encrypted_data = aes_encrypt(params, aes_key)
            body['data'] = encrypted_data
        except Exception as e:
            print(f"加密失败: {e}")
            return None
    else:
        # 如果没有提供密钥，直接传递参数（仅用于测试）
        body.update(params)
    
    # 发送POST请求
    url = HOST + PATH
    try:
        response = requests.post(url, headers=headers, data=body)
        response.raise_for_status()  # 如果响应状态码不是200会抛出异常
        return response.text
    except requests.exceptions.RequestException as e:
        print(f"请求失败: {e}")
        return None
    except Exception as e:
        print(f"未知错误: {e}")
        return None


def usage_example():
    """
    使用示例和说明
    """
    print("=" * 50)
    print("外部API客户端使用说明")
    print("=" * 50)
    
    print("\n1. 安装依赖:")
    print("   pip install requests pycryptodome")
    
    print("\n2. 基本用法:")
    print("   # 设置你的AppCode")
    print("   APPCODE = '你的实际AppCode'")
    print()
    print("   # 调用API")
    print("   result = call_api(")
    print("       city_name='南京市',")
    print("       country_name='鼓楼区',")
    print("       block='某小区',")
    print("       model=['型号1', '型号2'],")
    print("       model_case_limit=5,")
    print("       sort=0,")
    print("       aes_key='你的AES密钥'")
    print("   )")
    
    print("\n3. 参数说明:")
    print("   - city_name: 城市名称（精确匹配）")
    print("   - country_name: 区县名称（精确匹配）")
    print("   - block: 小区名称（模糊匹配）")
    print("   - model: 型号（最多10个）")
    print("   - model_case_limit: 返回记录数量限制（默认10条）")
    print("   - sort: 排序方式")
    print("       0 - 默认按口碑排序")
    print("       1 - 浏览降序")
    print("       2 - 浏览升序")
    print("       3 - 分享降序")
    print("       4 - 分享升序")
    print("       5 - 收藏降序")
    print("       6 - 收藏升序")
    print("   - aes_key: AES加密密钥（如果API要求加密）")
    
    print("\n4. 注意事项:")
    print("   - 请将APPCODE替换为你的实际AppCode")
    print("   - 如果API要求参数加密，请提供aes_key参数")
    print("   - AES加密的具体实现可能需要根据API文档调整")
    print("   - 在生产环境中，确保密钥的安全存储")


if __name__ == "__main__":
    # 显示使用说明
    usage_example()
    
    # 示例调用（需要替换为实际的AppCode和密钥）
    print("\n" + "=" * 50)
    print("API调用示例")
    print("=" * 50)
    
    # 注意：以下仅为示例，请替换为实际值
    APPCODE = "你的实际AppCode"
    AES_KEY = "你的实际AES密钥"
    
    print("\n正在调用API...")
    result = call_api(
        city_name="南京市",
        country_name="鼓楼区",
        block="某小区",
        model=["型号1", "型号2"],
        model_case_limit=5,
        sort=0,
        aes_key=AES_KEY  # 如果不需要加密，可以移除此参数
    )
    
    if result:
        print("API调用成功!")
        print("响应内容:", result)
    else:
        print("API调用失败!")
