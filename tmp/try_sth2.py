# -*- coding: utf-8 -*-
"""
    口碑地图API调用示例
"""
import requests
import uuid
import json
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import base64


# API配置
HOST = "https://external-api2405.iwxapi.com"
PATH = "/external/topic/index"
METHOD = "POST"
APPCODE = "420fe1ff8b3e4477ac2910605a930ed4"  # 请替换为你自己的有效AppCode
IV = b'7b81ce632704c372'  # 确保是16字节长度

def aes_encrypt(data, key):
    """
    使用AES加密数据
    :param data: 要加密的数据（字典）
    :param key: 加密密钥
    :return: 加密后的数据（base64编码）
    """
    # 将数据转换为JSON字符串
    json_data = json.dumps(data, ensure_ascii=False)
    print(f"加密前的参数: {data}")
    print(f"JSON字符串: {json_data}")
    
    # 确保IV长度为16字节
    iv_bytes = IV[:16] if len(IV) >= 16 else IV.ljust(16, b'\0')
    
    # 初始化AES加密器（这里假设使用AES-128-CBC模式，实际使用时需要根据API要求调整）
    # 注意：IV（初始化向量）在实际使用中应该是随机的，这里为了示例使用固定值
    key_bytes = key.encode('utf-8')[:16].ljust(16, b'\0')
    cipher = AES.new(key_bytes, AES.MODE_CBC, iv_bytes)
    
    # 对数据进行PKCS7填充并加密
    padded_data = pad(json_data.encode('utf-8'), AES.block_size)
    encrypted_data = cipher.encrypt(padded_data)
    
    # 返回base64编码的结果
    result = base64.b64encode(encrypted_data).decode('utf-8')
    print(f"加密后的数据: {result}")
    return result

def aes_decrypt(encrypted_data, key):
    """
    使用AES解密数据
    :param encrypted_data: 加密的数据（base64编码）
    :param key: 解密密钥
    :return: 解密后的数据（字符串）
    """
    try:
        # 解码base64数据
        encrypted_bytes = base64.b64decode(encrypted_data)
        
        # 确保IV长度为16字节
        iv_bytes = IV[:16] if len(IV) >= 16 else IV.ljust(16, b'\0')
        
        # 确保密钥长度为16字节
        key_bytes = key.encode('utf-8')[:16].ljust(16, b'\0')
        
        # 初始化AES解密器
        cipher = AES.new(key_bytes, AES.MODE_CBC, iv_bytes)
        
        # 解密并去除填充
        decrypted_data = cipher.decrypt(encrypted_bytes)
        unpadded_data = unpad(decrypted_data, AES.block_size)
        
        # 返回解密后的数据
        return unpadded_data.decode('utf-8')
    except Exception as e:
        print(f"解密失败: {e}")
        return None

def format_json_data(json_string):
    """
    格式化JSON数据以便更好地显示
    :param json_string: JSON字符串
    :return: 格式化后的JSON字符串
    """
    try:
        # 解析JSON字符串
        data = json.loads(json_string)
        # 格式化并返回
        return json.dumps(data, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"格式化JSON数据失败: {e}")
        return json_string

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
    :param aes_key: AES加密密钥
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
        # 如果model是列表，转换为逗号分隔的字符串
        if isinstance(model, list):
            params['model'] = ','.join(model)
        else:
            params['model'] = model
    if model_case_limit:
        params['model_case_limit'] = model_case_limit
    if sort is not None:
        params['sort'] = sort
    
    # 检查必需参数
    if not city_name:
        print("警告: 城市参数是必需的")
    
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
        encrypted_data = aes_encrypt(params, aes_key)
        body['data'] = encrypted_data
    else:
        # 如果没有提供密钥，直接传递参数（仅用于测试）
        body.update(params)
    
    # 发送POST请求
    url = HOST + PATH
    try:
        response = requests.post(url, headers=headers, data=body, timeout=30)
        # 添加调试信息
        print(f"请求URL: {url}")
        print(f"请求头: {headers}")
        print(f"请求体: {body}")
        print(f"响应状态码: {response.status_code}")
        print(f"响应头: {response.headers}")
        
        # 设置正确的编码
        response.encoding = 'utf-8'
        
        # 如果提供了AES密钥，尝试解密响应
        if aes_key:
            try:
                # 解析JSON响应
                response_json = json.loads(response.text)
                if response_json.get("code") == 200 and "data" in response_json:
                    # 解密数据部分
                    decrypted_data = aes_decrypt(response_json["data"], aes_key)
                    if decrypted_data:
                        # 格式化解密后的数据
                        formatted_data = format_json_data(decrypted_data)
                        response_json["data"] = formatted_data
                        return json.dumps(response_json, ensure_ascii=False, indent=2)
            except json.JSONDecodeError:
                pass  # 如果不是JSON格式，直接返回原始响应
        
        return response.text
    except Exception as e:
        print(f"请求失败: {e}")
        return None


def koubei_map_api(city_name, country_name, block, model, model_case_limit, sort, aes_key):
    """
    口碑地图API调用
    """
    # 替换为你的实际AES密钥
    AES_KEY = "d50fcb63090822aa"  # 请替换为实际的有效AES密钥
    
    # 根据API的要求，始终使用AES加密
    print("使用AES加密调用API:")
    result = call_api(
        city_name="南京市",
        country_name="鼓楼区",
        block="龙江花园",
        model=["DR1800SWi"],
        model_case_limit=5,
        sort=0,
        aes_key=AES_KEY  # 提供AES密钥进行加密和解密
    )
    
    print("API响应结果:")
    print(result)




# 使用示例
if __name__ == "__main__":
   
    # 如果你想测试解密功能，可以使用以下代码
    # print("\n" + "="*50 + "\n")
    # print("测试单独解密功能:")
    # # 这里使用从API响应中获取的加密数据
    # encrypted_data = "yfuAlji6Kjqz0YPOgXsMJQ=="  # 替换为实际的加密数据
    # decrypted_data = aes_decrypt(encrypted_data, AES_KEY)
    # print(f"解密后的数据: {decrypted_data}")
    pass
