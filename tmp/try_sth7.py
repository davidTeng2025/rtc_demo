# 在这里，您可以通过 'args'  获取节点中的输入变量，并通过 'ret' 输出结果
# 'args' 已经被正确地注入到环境中
# 下面是一个示例，首先获取节点的全部输入参数params，其次获取其中参数名为'input'的值：
# params = args.params; 
# input = params['input'];
# 下面是一个示例，输出一个包含多种数据类型的 'ret' 对象：
# ret: Output =  { "name": '小明', "hobbies": ["看书", "旅游"] };
import re
import json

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

# 字段名映射字典
FIELD_MAPPING = {
    "商品ID": "product_id",
    "商品名称": "product_name",
    "城市": "city",
    "分类名称": "product_cls",
    "AI描述": "prod_desc",
    "价格": "price"
}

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


def sbuhit(sbu_str, ctn):
    sbu_list = sbu_str.replace("，",",").split(",")
    print(sbu_list, ctn)
    for sbu in sbu_list:
        if sbu in ctn:
            return True
    return False
    pass

def run(params: dict):

    data = params["input"]
    city = params["city"]
    sbu = params["sbu"]

    # # ==== 3. 批量解析 ====
    products = []
    if data:
        data = data["chunks"]        
        for chunk in data:
            ctn = parse_content_to_dict_v2(chunk['content'])
            if "城市" in ctn:
                city_l = ctn["城市"].split(",")
                print(city_l)
                for city_ in city_l:
                    if (city in city_) or (city_ in city):
                        products.append(ctn)
    print(products)
    # 构建输出对象
    if products:
        products = map_field_names(products)
    print(products)
    # 过滤    
    if sbu and sbu != "":        
        # products = [p for p in products if (sbu in p["product_name"] or sbu in p["prod_desc"])]
        products = [p for p in products if (sbuhit(sbu, p["product_name"] + " " + p["prod_desc"] + " " + p["product_cls"]))]
    print(products)
    for p in products:
        p["scene"] = "SRV"
    
    next_sent = "请点击下方卡片查看服务详情并完成预约，下单后我们会尽快安排师傅上门。" if len(products) else "目前小程序尚未上线该服务，联系我们的专属客服。"
    out_data = {
        "next_sentence": next_sent,
        "data": products
    }
    ret = {
        "output": out_data # 拼接两次入参 input 的值
    }
    return ret

if __name__ == "__main__":
    params = {
    "city": "深圳",
    "input": {
        "chunks": [
            {
                "content": "<table><caption>商品信息</caption><tr><th>fieldName</th><th>fieldValue</th></tr><tr><td>商品ID</td><td>664</td></tr><tr><td>商品名称</td><td>组合套餐深圳</td></tr><tr><td>分类名称</td><td>电热水器保养</td></tr><tr><td>价格</td><td>20</td></tr><tr><td>AI描述</td><td>包含厨房台盆清洗、灶台焕新清洁和燃气热水器安检服务</td></tr><tr><td>城市</td><td>惠州市,深圳市</td></tr></table>\n",
                "content_ltks": "商品信息 fieldnam fieldvalu 商品 id 664 商品名称 组合 套餐 深圳 分类 名称 电热水器 保养 价格 20 ai 描述 包含 厨房 台 盆 清洗 灶台 焕新 清洁 和 燃气 热水器 安检 服务 城市 惠州市 深圳市",
                "document_id": "d492f1c8c5b211f0bc155ad34183e297",
                "document_keyword": "temp_0f619c67-2028-4303-a4d8-1ff50e824447_同步服务信息到ragflow.xlsx",
                "highlight": "商品信息fieldnam fieldvalu商品id 664商品名称组合套餐深圳分类名称<em>电热水器</em> <em>保养</em>价格20 ai描述包含厨房台盆清洗灶台焕新清洁和燃气...<em>热水器</em>安检服务城市惠州市深圳市",
                "id": "cde9faefa9955161",
                "image_id": "",
                "important_keywords": [
                "组合套餐深圳",
                " 电热水器保养",
                " 厨房台盆清洗"
                ],
                "kb_id": None,
                "positions": [],
                "similarity": "0.596298743121599",
                "term_similarity": "0.85185534731657",
                "vector_similarity": 0
            },
            {
                "content": "<table><caption>商品信息</caption><tr><th>fieldName</th><th>fieldValue</th></tr><tr><td>商品ID</td><td>645</td></tr><tr><td>商品名称</td><td>电热水器保养南京</td></tr><tr><td>分类名称</td><td>电热水器保养</td></tr><tr><td>价格</td><td>0</td></tr><tr><td>AI描述</td><td></td></tr><tr><td>城市</td><td>南京市</td></tr></table>\n",
                "content_ltks": "商品信息 fieldnam fieldvalu 商品 id 645 商品名称 电热水器 保养 南京 分类 名称 电热水器 保养 价格 0 ai 描述 城市 南京市",
                "document_id": "d3d868eec5b211f0b25f5ad34183e297",
                "document_keyword": "temp_6082c681-7a50-485d-a026-475c93dd40b2_同步服务信息到ragflow.xlsx",
                "highlight": "商品信息fieldnam fieldvalu商品id 645商品名称<em>电热水器保养</em>南京分类名称<em>电热水器保养</em>价格0 ai描述城市南京市",
                "id": "14cc5f7272f38d59",
                "image_id": "",
                "important_keywords": [
                "电热水器保养",
                " 南京市",
                " 商品ID 645"
                ],
                "kb_id": None,
                "positions": [],
                "similarity": "0.501232898356851",
                "term_similarity": "0.716046997652645",
                "vector_similarity": 0
            }
            ],
            "doc_aggs": None,
            "total": 2
        },
        "sbu": "电热水器"
    }

    res = run(params)
    print(res)