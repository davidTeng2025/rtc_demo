#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试解析函数的完整示例（不使用BeautifulSoup）
"""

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


# 测试数据1：深圳的匹配数据
test_data_shenzhen = {
    "city": "深圳",
    "input": {
        "chunks": [
            {
                "content": "<table><caption>商品信息</caption><tr><th>fieldName</th><th>fieldValue</th></tr><tr><td>商品ID</td><td>643</td></tr><tr><td>商品名称</td><td>烟机清洗（半拆洗）</td></tr><tr><td>分类名称</td><td>油烟机清洗</td></tr><tr><td>价格</td><td>188</td></tr><tr><td>AI描述</td><td>卖点\n 1、深层去油污\n 2、高温蒸汽洗\n 3、使用寿命长\n \n 痛点\n 油烟机不深度清洁 影响身体健康\n 1、重油污难清洁\n 2、噪音变大\n 3、吸力差 油烟味道大\n \n 服务步骤\n 六步标准化服务，为您轻松解决难题\n 1、清洗前准备\n 2、验机*\n 3、安装烟机防护罩\n 4、清洗烟机内腔及附件\n 5、表面擦拭\n 6、用户验收\n \n 服务承诺\n 好风好水 您身边的家电管家：\n 自营团队 杜绝服务外包\n 培训考核 严格认证上岗\n 专业服务工程师 健康有保障\n 标准化服务操作 效果看得见\n 五重保障 安心守护 ：\n 先安检后清洗、30天质保、不满意重洗、90分钟最低服务时长保障、不按标准收费双倍赔</td></tr><tr><td>城市</td><td>惠州市,深圳市</td></tr></table>\n",
                "document_id": "4ea837aab93f11f099125ad34183e297",
                "similarity": "0.344980669447563"
            }
        ]
    }
}

# 测试数据2：广州的匹配数据
test_data_guangzhou = {
    "city": "广州",
    "input": {
        "chunks": [
            {
                "content": "<table><caption>商品信息</caption><tr><th>fieldName</th><th>fieldValue</th></tr><tr><td>商品ID</td><td>664</td></tr><tr><td>商品名称</td><td>组合套餐</td></tr><tr><td>分类名称</td><td>电热水器保养</td></tr><tr><td>价格</td><td>2000</td></tr><tr><td>AI描述</td><td>包含厨房台盆清洗、灶台焕新清洁和燃气热水器安检服务</td></tr><tr><td>城市</td><td>广州市,惠州市</td></tr></table>\n",
                "document_id": "1b5bde98afca11f0b82d5ad34183e297",
                "similarity": "0.397046237395689"
            }
        ]
    }
}

# 测试数据3：不匹配的数据
test_data_beijing = {
    "city": "北京",
    "input": {
        "chunks": [
            {
                "content": "<table><caption>商品信息</caption><tr><th>fieldName</th><th>fieldValue</th></tr><tr><td>商品ID</td><td>643</td></tr><tr><td>商品名称</td><td>烟机清洗（半拆洗）</td></tr><tr><td>分类名称</td><td>油烟机清洗</td></tr><tr><td>价格</td><td>188</td></tr><tr><td>AI描述</td><td>卖点\n 1、深层去油污\n 2、高温蒸汽洗\n 3、使用寿命长\n \n 痛点\n 油烟机不深度清洁 影响身体健康\n 1、重油污难清洁\n 2、噪音变大\n 3、吸力差 油烟味道大\n \n 服务步骤\n 六步标准化服务，为您轻松解决难题\n 1、清洗前准备\n 2、验机*\n 3、安装烟机防护罩\n 4、清洗烟机内腔及附件\n 5、表面擦拭\n 6、用户验收\n \n 服务承诺\n 好风好水 您身边的家电管家：\n 自营团队 杜绝服务外包\n 培训考核 严格认证上岗\n 专业服务工程师 健康有保障\n 标准化服务操作 效果看得见\n 五重保障 安心守护 ：\n 先安检后清洗、30天质保、不满意重洗、90分钟最低服务时长保障、不按标准收费双倍赔</td></tr><tr><td>城市</td><td>惠州市,深圳市</td></tr></table>\n",
                "document_id": "4ea837aab93f11f099125ad34183e297",
                "similarity": "0.344980669447563"
            }
        ]
    }
}


def print_result(title, result):
    """打印测试结果"""
    print(f"\n{'='*50}")
    print(f"{title}")
    print(f"{'='*50}")
    if result:
        for i, product in enumerate(result, 1):
            print(f"\n产品 {i}:")
            print(f"  商品ID: {product.get('商品ID', 'N/A')}")
            print(f"  商品名称: {product.get('商品名称', 'N/A')}")
            print(f"  分类名称: {product.get('分类名称', 'N/A')}")
            print(f"  价格: {product.get('价格', 'N/A')}")
            print(f"  城市: {product.get('城市', 'N/A')}")
            print(f"  文档ID: {product.get('document_id', 'N/A')}")
            print(f"  相似度: {product.get('similarity', 'N/A')}")
    else:
        print("未找到匹配的产品")


def print_mapped_result(title, result):
    """打印映射后的测试结果"""
    print(f"\n{'='*50}")
    print(f"{title}")
    print(f"{'='*50}")
    if result:
        for i, product in enumerate(result, 1):
            print(f"\n产品 {i}:")
            print(f"  product_id: {product.get('product_id', 'N/A')}")
            print(f"  product_name: {product.get('product_name', 'N/A')}")
            print(f"  product_cls: {product.get('product_cls', 'N/A')}")
            print(f"  price: {product.get('price', 'N/A')}")
            print(f"  city: {product.get('city', 'N/A')}")
            print(f"  document_id: {product.get('document_id', 'N/A')}")
            print(f"  similarity: {product.get('similarity', 'N/A')}")
    else:
        print("未找到匹配的产品")


if __name__ == "__main__":
    print("开始测试解析函数...")
    
    # 测试深圳数据
    result1 = map_data_v2(test_data_shenzhen)
    print_result("深圳数据测试结果（中文字段名）", result1)
    
    # 显示映射后的结果
    mapped_result1 = map_field_names(result1)
    print_mapped_result("深圳数据测试结果（英文字段名）", mapped_result1)
    
    # 测试广州数据
    result2 = map_data_v2(test_data_guangzhou)
    print_result("广州数据测试结果（中文字段名）", result2)
    
    # 显示映射后的结果
    mapped_result2 = map_field_names(result2)
    print_mapped_result("广州数据测试结果（英文字段名）", mapped_result2)
    
    # 测试北京数据（应该不匹配）
    result3 = map_data_v2(test_data_beijing)
    print_result("北京数据测试结果（预期无匹配）", result3)
    
    print(f"\n{'='*50}")
    print("测试完成")
    print(f"{'='*50}")
