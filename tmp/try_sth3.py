import requests
import json

def set_coze_variables(bot_id, connector_id, connector_uid, bearer_token, user_profile):
    """设置Coze机器人的用户画像变量(u_profile)

    Args:
        bot_id (str): 机器人ID
        connector_id (str): 连接器ID
        connector_uid (str): 连接器用户ID
        bearer_token (str): 认证令牌
        user_profile (str): 用户画像变量(u_profile)
    
    Returns:
        dict: 响应数据
    """
    # API配置
    url = "https://api.coze.cn/v1/variables"
    
    # 请求头
    headers = {
        "Authorization": f"Bearer {bearer_token}",
        "Content-Type": "application/json"
    }
    
    # 请求数据
    data = {
        "bot_id": bot_id,
        "connector_id": connector_id,
        "connector_uid": connector_uid,
        "data": [{"keyword":"u_profile","value":user_profile}]
    }
    
    try:
        # 发送PUT请求
        response = requests.put(url, headers=headers, json=data)
        
        # 输出响应信息
        print(f"状态码: {response.status_code}")
        print(f"响应头: {response.headers}")
        print(f"响应内容: {response.text}")
        
        # 如果响应是JSON格式，尝试解析并格式化输出
        try:
            response_json = response.json()
            print("格式化的响应内容:")
            print(json.dumps(response_json, ensure_ascii=False, indent=2))
        except json.JSONDecodeError:
            # 如果不是JSON格式，直接输出文本
            print("响应内容:")
            print(response.text)
            
        return response
    except Exception as e:
        print(f"请求失败: {e}")
        return None

def get_coze_variables(bot_id, connector_id, connector_uid, bearer_token):
    """
    用于读取Coze机器人的用户画像的变量(u_profile)
    
    Args:
        bot_id (str): 机器人ID
        connector_id (str): 连接器ID
        connector_uid (str): 连接器用户ID
        bearer_token (str): 认证令牌
    
    Returns:
        dict: 用户画像的变量(u_profile)
    """
    # API配置
    url = f"https://api.coze.cn/v1/variables?bot_id={bot_id}&connector_id={connector_id}&connector_uid={connector_uid}"
    
    # 请求头
    headers = {
        "Authorization": f"Bearer {bearer_token}",
        "Content-Type": "application/json"
    }
    
    try:
        # 发送GET请求
        response = requests.get(url, headers=headers)
        
        # 输出响应信息
        print(f"状态码: {response.status_code}")
        print(f"响应头: {response.headers}")
        print(f"响应内容: {response.text}")
        
        # 如果响应是JSON格式，尝试解析并格式化输出
        try:
            response_json = response.json()
            print("格式化的响应内容:")
            print(json.dumps(response_json, ensure_ascii=False, indent=2))
            return response_json
        except json.JSONDecodeError:
            # 如果不是JSON格式，直接输出文本
            print("响应内容:")
            print(response.text)
            return {"content": response.text}
            
    except Exception as e:
        print(f"请求失败: {e}")
        return {"error": str(e)}

"""
curl --location --request GET 'https://api.coze.cn/v1/variables?app_id=7448857477636685850&bot_id=74931510***9&connector_id=1024' \
--header 'Authorization: Bearer pat_Q8LmOJU9mRCUzNCdnq6DMakFsm*****' \
--header 'Content-Type: application/json'
"""

import json
def try_sth2_v2(params: dict) -> dict:    
    hitflag = False
    if params["u_profile"] and params["u_profile"] != "":
        u_profile_d = json.loads(params["u_profile"])
        sbu = params["sbu"].split(",")  
        # print(u_profile_d)      
        if "family_devices" in u_profile_d:        
            # print("family_devices in u_profile_d")
            devices = u_profile_d["family_devices"]        
            for dvc in devices:
                for sbu_i in sbu:
                    print(sbu_i)
                    print(dvc["device_name"])
                    if sbu_i in dvc["device_name"]:
                        hitflag = True
                        break
                if hitflag:
                    break    
    # 构建输出对象
    ret: dict = {
        "out": hitflag
    }
    return ret






# 使用示例
if __name__ == "__main__":
    """
    {
        "city": "\"\"",
        "input": "净水机更换滤芯服务",
        "sbu": "净水机",
        "u_profile": ""
    }
    """
    params = {
        "u_profile": """{   "family_type": "亲子家庭",   "family_members": [     {       "nickname": "",       "family_role": "母亲",       "age_group": "青年(18-40岁)",       "personal_notes": ""     },     {       "nickname": "旺财",       "family_role": "宠物",       "pet_breed": "狗",       "personal_notes": "金毛犬，性格温顺"     }   ],   "family_devices": [     {       "device_name": "",       "brand": "",       "usage_duration": "",       "remark": ""     }   ],   "family_life": {     "renovation_status": "1-3年",     "ventilation_frequency": "",     "cooking_frequency": "",     "cooking_habit": "",     "water_source": "烧开水",     "smoking_status": ""   },   "notes": "" }""",
        "sbu": "油烟机",
        "input":"我想预约油烟机清洗服务",
        "city":""
    }

    ret = try_sth2_v2(params)
    print(ret)

    bot_id = "7551669533065609231"
    bot_id = "7577278251928977460"
    connector_id = "1024"
    connector_uid = "321"
    connector_uid = "545"
    bearer_token = "sat_QWsZC7AvmydnGlgJGtsWNYKPSoCq442mSL74UPV9du2O9fD43e3vj5ZNKv7WS4FG"
    # u_profile = "购买过的家电产品：AO史密斯油烟机（2022年11月购买，至今使用3年）、AO史密斯洗碗机（2024年12月购买）  所在城市：深圳（提及深圳的空调清洗服务、热水器保养服务等本地化服务）  家庭成员：2口人（明确提及“家中有2口人”）"
    # 设置变量示例
    # u_profile = "我家有3岁宝宝，老公爱喝茶，平常喝桶装水、艾欧史密斯热水器"
    # u_profile = json.dumps(
    #     {
    #         "family_members": [
    #             {
    #             "family_type": "幸福之家",
    #             "nickname": "王强",
    #             "family_role": "男方",
    #             "human_age_group": "中年(41-65岁)",
    #             "pet_breed": None,
    #             "remarks": "主要负责家中的维修和保养工作"
    #             },
    #             {
    #             "family_type": "幸福之家",
    #             "nickname": "李芳",
    #             "family_role": "女方",
    #             "human_age_group": "青年(18-40岁)",
    #             "pet_breed": None,
    #             "remarks": "注重居家整洁与舒适度"
    #             }
    #         ],
    #         "household_devices": [
    #             {
    #             "device_category": "油烟机",
    #             "brand": "A.O.史密斯",
    #             "usage_duration": "常用(3-5年)",
    #             "remarks": "2022年11月购买，使用3年，吸力稳定"
    #             },
    #             {
    #             "device_category": "洗碗机",
    #             "brand": "A.O.史密斯",
    #             "usage_duration": "全新(1年内)",
    #             "remarks": "2024年12月购买，自动烘干功能好用"
    #             }
    #         ],
    #         "family_life": {
    #             "is_new_renovation": "未知",
    #             "daily_ventilation_frequency": "经常",
    #             "daily_cooking_frequency": "1-2次/天",
    #             "cooking_habits": [
    #             "爆炒",
    #             "蒸煮"
    #             ],
    #             "drinking_water_source": [
    #             "净水器直饮",
    #             "烧开水"
    #             ],
    #             "smoking_status": [
    #             "不吸烟"
    #             ]
    #         },
    #         "notes": "家有2口人，居住在深圳，关注本地化服务（空调清洗、热水器保养等）。"
    #     }
    # )

    u_profile = json.dumps(
        {
            "family_devices": [
                {
                "device_name": "油烟机",
                "remark": "",
                "id": 50,
                "brand": "艾欧史密斯",
                "usage_duration": ""
                }
            ],
            "notes": "",
            "city": "南京市",
            "family_members": [],
            "family_type": "PARENT_CHILD",
            "family_name": "我的家庭",
            "family_life": {
                    "smoking_status": "90",
                    "cooking_frequency": "85",
                    "cooking_habit": "未知",
                    "water_source": "0",
                    "id": 3,
                    "ventilation_frequency": "80",
                    "renovation_status": "0"
                }
        }
    )
    # print("用户画像数据如下：", u_profile)
    # # connector_uid = "363"
    # set_coze_variables(bot_id, connector_id, connector_uid, bearer_token, u_profile)
    
    # 读取变量示例（请替换为实际参数）
    get_coze_variables(
        bot_id=bot_id, 
        connector_id=connector_id,
        connector_uid=connector_uid,
        bearer_token=bearer_token
    )
