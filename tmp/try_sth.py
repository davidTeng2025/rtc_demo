import re

# 字段名映射字典
FIELD_MAPPING = {
    "商品ID": "product_id",
    "商品名称": "product_name",
    "城市": "city",
    "分类名称": "product_cls",
    "AI描述": "product_desc",
    "价格": "price"
}

def parse_content_to_dict_v2(content: str) -> dict:
    """
    将包含HTML表格的content字符串解析为字典（不使用BeautifulSoup）
    """
    # 移除换行符以便更好地处理
    content = content.replace('\n', '').replace('\r', '')
    
    # 使用正则表达式提取表格数据
    # 首先找到表格
    table_pattern = r'<table[^>]*>(.*?)</table>'
    table_match = re.search(table_pattern, content, re.DOTALL | re.IGNORECASE)
    
    if not table_match:
        return {}
    
    table_content = table_match.group(1)
    
    # 提取所有的行
    row_pattern = r'<tr[^>]*>(.*?)</tr>'
    rows = re.findall(row_pattern, table_content, re.DOTALL | re.IGNORECASE)
    
    if len(rows) < 2:
        return {}  # 至少需要标题行和一行数据
    
    result = {}
    
    # 跳过标题行，从第二行开始处理
    for row in rows[1:]:
        # 提取单元格
        cell_pattern = r'<t[dh][^>]*>(.*?)</t[dh]>'
        cells = re.findall(cell_pattern, row, re.DOTALL | re.IGNORECASE)
        
        if len(cells) >= 2:
            # 清理单元格内容，移除HTML标签
            field_name = re.sub(r'<[^>]+>', '', cells[0]).strip()
            field_value = re.sub(r'<[^>]+>', '', cells[1]).strip()
            result[field_name] = field_value
    
    return result


def map_data_v2(data: dict) -> list:
    """
    处理新的数据格式，提取并解析商品信息
    """
    city = data.get("city", "")
    input_data = data.get("input", {}).get("chunks", [])
    
    products = []
    for i, chunk in enumerate(input_data):
        content = chunk.get("content", "")
        parsed_data = parse_content_to_dict_v2(content)
        
        # 检查是否存在"城市"字段
        if "城市" in parsed_data:
            city_value = parsed_data["城市"]
            city_list = [c.strip() for c in city_value.split(",")]
            
            # 检查目标城市是否在支持的城市列表中（使用更宽松的匹配）
            city_match = False
            for supported_city in city_list:
                # 检查目标城市是否是支持城市的一部分
                if city in supported_city or supported_city in city:
                    city_match = True
                    break
            
            if city_match:
                # 添加文档ID和其他有用信息
                parsed_data["document_id"] = chunk.get("document_id", "")
                parsed_data["similarity"] = chunk.get("similarity", "")
                products.append(parsed_data)
                
    return products


def map_field_names(data_list: list) -> list:
    """
    将数据列表中的中文字段名映射为英文字段名
    
    参数:
        data_list (list): 包含字典的列表，字典的键为中文字段名
        
    返回:
        list: 字段名已映射为英文的字典列表
        
    映射关系:
        商品ID -> product_id
        商品名称 -> product_name
        城市 -> city
        分类名称 -> product_cls
        AI描述 -> product_desc
        价格 -> price
    """
    mapped_data = []
    
    for data_dict in data_list:
        mapped_dict = {}
        for chinese_name, value in data_dict.items():
            # 如果有映射关系，则使用英文字段名，否则保持原字段名
            english_name = FIELD_MAPPING.get(chinese_name, chinese_name)
            mapped_dict[english_name] = value
        mapped_data.append(mapped_dict)
    
    return mapped_data


def parse_semicolon_content(content: str) -> dict:
    """
    解析以分号分隔的键值对格式的内容
    
    参数:
        content (str): 以分号分隔的键值对字符串，格式为 "key1:value1; key2:value2; ..."
        
    返回:
        dict: 解析后的键值对字典
    """
    result = {}
    
    # 按分号分割各个键值对
    pairs = content.split(';')
    
    for pair in pairs:
        # 去除首尾空格
        pair = pair.strip()
        
        # 查找第一个冒号的位置，避免冒号在值中出现时被错误分割
        colon_index = pair.find(':')
        
        if colon_index != -1:
            # 提取键和值
            key = pair[:colon_index].strip()
            value = pair[colon_index + 1:].strip()
            
            # 如果键不为空，则添加到结果字典中
            if key:
                result[key] = value
    
    return result


def map_data_v3(data: dict) -> list:
    """
    处理test_data_2格式的数据，提取并解析商品信息
    
    参数:
        data (dict): 包含chunks的数据字典
        
    返回:
        list: 解析后的商品信息列表
    """
    # 获取chunks数据
    chunks = data.get("data", {}).get("chunks", [])
    
    products = []
    for chunk in chunks:
        content = chunk.get("content", "")
        # 使用新的解析函数处理content
        parsed_data = parse_semicolon_content(content)
        
        # 添加文档ID和其他有用信息
        parsed_data["document_id"] = chunk.get("document_id", "")
        parsed_data["similarity"] = chunk.get("similarity", "")
        parsed_data["id"] = chunk.get("id", "")
        
        products.append(parsed_data)
        
    return products


# 测试新函数的示例数据
test_data = {
  "city": "深圳",
  "input": {
    "chunks": [
      {
        "content": "<table><caption>商品信息</caption><tr><th>fieldName</th><th>fieldValue</th></tr><tr><td>商品ID</td><td>643</td></tr><tr><td>商品名称</td><td>烟机清洗（半拆洗）</td></tr><tr><td>分类名称</td><td>油烟机清洗</td></tr><tr><td>价格</td><td>188</td></tr><tr><td>AI描述</td><td>卖点\n 1、深层去油污\n 2、高温蒸汽洗\n 3、使用寿命长\n \n 痛点\n 油烟机不深度清洁 影响身体健康\n 1、重油污难清洁\n 2、噪音变大\n 3、吸力差 油烟味道大\n \n 服务步骤\n 六步标准化服务，为您轻松解决难题\n 1、清洗前准备\n 2、验机*\n 3、安装烟机防护罩\n 4、清洗烟机内腔及附件\n 5、表面擦拭\n 6、用户验收\n \n 服务承诺\n 好风好水 您身边的家电管家：\n 自营团队 杜绝服务外包\n 培训考核 严格认证上岗\n 专业服务工程师 健康有保障\n 标准化服务操作 效果看得见\n 五重保障 安心守护 ：\n 先安检后清洗、30天质保、不满意重洗、90分钟最低服务时长保障、不按标准收费双倍赔</td></tr><tr><td>城市</td><td>惠州市,深圳市</td></tr></table>\n",
        "content_ltks": "tabl caption 商品信息 caption tr th fieldnam thth fieldvalu thtr tr td 商品 id td td 643 td tr tr td 商品名称 td td 烟机 清洗 半 拆洗 td tr tr td 分类 名称 td td 油烟机 清洗 td tr tr td 价格 td td 188 td tr tr td ai 描述 td td 卖点 1 深层 去 油污 2 高温 蒸汽 洗 3 使用寿命 长 痛点 油烟机 不 深度 清洁 影响 身体健康 1 重 油污 难 清洁 2 噪音 变大 3 吸力 差 油烟味 道大 服务 步骤 六步 标准化 服务 为 您 轻松 解决 难题 1 清洗 前 准备 2 验 机 3 <em>安装</em>烟机防护罩4清洗烟机内腔及附件5表面擦拭6用户验收<em>服务</em>承诺好风好水您...身边的家电管家自营团队杜绝服务外包培训考核严格认证上岗专业<em>服务</em>工程师健康有保障标准化<em>服务</em>操作效果看得见五重保障安心守护先安检后清洗30...天质保不满意重洗90分钟最低<em>服务</em>时长保障不按标准收费双倍赔 td tr tr td城市td td惠州市深圳市td tr tabl",
        "document_id": "4ea837aab93f11f099125ad34183e297",
        "document_keyword": "temp_b151f505-98c4-4b30-b446-64e2a279a4d6_同步服务信息到ragflow.xlsx",
        "highlight": "ai描述td td卖点1深层去油污2高温蒸汽洗 3使用寿命长痛点油烟机不深度清洁影响身体健康1重油污难清洁2噪音变大3吸力差油烟味道大<em>服务</em>...步骤六步标准化<em>服务</em>为您轻松解决难题1清洗前准备2验机 3 <em>安装</em>烟机防护罩4清洗烟机内腔及附件5表面擦拭6用户验收<em>服务</em>承诺好风好水您...身边的家电管家自营团队杜绝服务外包培训考核严格认证上岗专业<em>服务</em>工程师健康有保障标准化<em>服务</em>操作效果看得见五重保障安心守护先安检后清洗30...天质保不满意重洗90分钟最低<em>服务</em>时长保障不按标准收费双倍赔 td tr tr td城市td td惠州市深圳市td tr tabl",
        "id": "ebb9fbec0cb9f125",
        "image_id": "",
        "important_keywords": [
          "烟机清洗",
          " 油烟机清洗",
          " 深层去油污"
        ],
        "kb_id": None,
        "positions": [],
        "similarity": "0.344980669447563",
        "term_similarity": "0.492829527782233",
        "vector_similarity": 0
      }
    ]
  }
}

test_data_2 = {
  "code": 0,
  "data": {
    "chunks": [
      {
        "id": "f8199fa61a3c0f40",
        "important_keywords": [
          "CXW-200-S7",
          " 大吸力也安静",
          " 顶侧双吸"
        ],
        "term_similarity": "0.306361388824681",
        "vector_similarity": 0,
        "content": "型号:CXW-200-S7; SBU名称:烟机; 是否ailink:支持Ai-Link; 描述:大吸力也安静，爆炒挡也安静；顶侧双吸，挑战油烟零逃逸；风量精确数显; 标题:【CXW-200-S7】A.O.史密斯「瀞」油烟机 大吸力也安静 爆炒挡也安静 ",
        "document_keyword": "cop_products_1761803751914.xlsx",
        "highlight": "型号cxw 200 s7 sbu名称烟机是否ailink支持ai link描述<em>大</em> <em>吸力</em>也安静爆炒挡也安静<em>顶</em> <em>侧</em> <em>双</em> <em>吸</em>挑战<em>油烟</em>零逃逸<em>风量</em>精确数显标题cxw...200 s7 ao <em>史密斯</em>瀞<em>油烟机</em> <em>大</em> <em>吸力</em>也安静爆炒挡也安静",
        "image_id": "",
        "kb_id": None,
        "positions": [],
        "similarity": "0.214452972177277",
        "content_ltks": "型号 cxw 200 s7 sbu 名称 烟机 是否 ailink 支持 ai link 描述 大 吸力 也 安静 爆炒 挡 也 安静 顶 侧 双 吸 挑战 油烟 零 逃逸 风量 精确 数显 标题 cxw 200 s7 ao 史密斯 瀞 油烟机 大 吸力 也 安静 爆炒 挡 也 安静",
        "document_id": "5ef8f0fcb8b011f08a9c5ad34183e297"
      }
    ],
    "doc_aggs": None,
    "total": 1
  },
  "message": None
}

if __name__ == "__main__":
    # 测试新函数
    print("=== 测试新的解析函数 ===")
    result = map_data_v2(test_data)
    print(f"解析结果（中文字段名）: {result}")
    
    # 测试字段名映射
    if result:
        mapped_result = map_field_names(result)
        print(f"映射后的结果（英文字段名）: {mapped_result}")


    # 测试处理test_data_2格式的新函数
    print("\n=== 测试处理test_data_2格式的新函数 ===")
    result_v3 = map_data_v3(test_data_2)
    print(f"解析结果: {result_v3}")
    
    # 测试字段名映射
    if result_v3:
        mapped_result_v3 = map_field_names(result_v3)
        print(f"映射后的结果（英文字段名）: {mapped_result_v3}")



        