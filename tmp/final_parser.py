#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
HTML表格数据解析器（适用于扣子平台）

该解析器专为扣子平台设计，仅使用标准库和允许的第三方库（requests_async, numpy），
不依赖其他第三方库如BeautifulSoup、pandas等。

功能：
1. 解析包含HTML表格的数据
2. 根据城市筛选匹配的商品信息
3. 提取商品的详细信息（ID、名称、分类、价格、描述等）
4. 将中文字段名映射为英文字段名

作者：Assistant
日期：2025年11月4日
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
    将包含HTML表格的content字符串解析为字典
    
    参数:
        content (str): 包含HTML表格的字符串
        
    返回:
        dict: 解析后的字段名-字段值字典
        
    示例:
        >>> content = "<table><tr><th>fieldName</th><th>fieldValue</th></tr><tr><td>商品ID</td><td>643</td></tr></table>"
        >>> parse_content_to_dict_v2(content)
        {'商品ID': '643'}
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
    处理新的数据格式，提取并解析商品信息，根据城市进行筛选
    
    参数:
        data (dict): 包含城市和输入数据的字典
            {
                "city": "深圳",
                "input": {
                    "chunks": [
                        {
                            "content": "<table>...</table>",
                            "document_id": "...",
                            "similarity": "..."
                        }
                    ]
                }
            }
            
    返回:
        list: 匹配城市条件的商品信息列表，每个商品包含原始数据和文档信息
        
    示例:
        >>> data = {
        ...     "city": "深圳",
        ...     "input": {
        ...         "chunks": [
        ...             {
        ...                 "content": "<table><tr><th>fieldName</th><th>fieldValue</th></tr><tr><td>商品ID</td><td>643</td></tr><tr><td>城市</td><td>惠州市,深圳市</td></tr></table>",
        ...                 "document_id": "doc123",
        ...                 "similarity": "0.8"
        ...             }
        ...         ]
        ...     }
        ... }
        >>> map_data_v2(data)
        [{'商品ID': '643', '城市': '惠州市,深圳市', 'document_id': 'doc123', 'similarity': '0.8'}]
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
        
    示例:
        >>> data = [{'商品ID': '643', '商品名称': '烟机清洗'}]
        >>> map_field_names(data)
        [{'product_id': '643', 'product_name': '烟机清洗'}]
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


# 使用示例
if __name__ == "__main__":
    # 示例数据
    sample_data = {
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
    
    print("=== HTML表格数据解析器演示 ===")
    print("输入数据:")
    print(f"  目标城市: {sample_data['city']}")
    print(f"  数据块数量: {len(sample_data['input']['chunks'])}")
    
    # 解析数据
    result = map_data_v2(sample_data)
    
    print("\n解析结果（中文字段名）:")
    if result:
        product = result[0]
        print(f"  找到 {len(result)} 个匹配的商品")
        print(f"  商品ID: {product.get('商品ID', 'N/A')}")
        print(f"  商品名称: {product.get('商品名称', 'N/A')}")
        print(f"  分类名称: {product.get('分类名称', 'N/A')}")
        print(f"  价格: {product.get('价格', 'N/A')}")
        print(f"  支持城市: {product.get('城市', 'N/A')}")
        print(f"  文档ID: {product.get('document_id', 'N/A')}")
        print(f"  相似度: {product.get('similarity', 'N/A')}")
        
        # 显示AI描述的前50个字符
        ai_desc = product.get('AI描述', 'N/A')
        print(f"  AI描述: {ai_desc[:50]}{'...' if len(ai_desc) > 50 else ''}")
        
        # 映射字段名
        print("\n映射字段名后的结果（英文字段名）:")
        mapped_result = map_field_names(result)
        mapped_product = mapped_result[0]
        print(f"  product_id: {mapped_product.get('product_id', 'N/A')}")
        print(f"  product_name: {mapped_product.get('product_name', 'N/A')}")
        print(f"  product_cls: {mapped_product.get('product_cls', 'N/A')}")
        print(f"  price: {mapped_product.get('price', 'N/A')}")
        print(f"  city: {mapped_product.get('city', 'N/A')}")
        print(f"  document_id: {mapped_product.get('document_id', 'N/A')}")
        print(f"  similarity: {mapped_product.get('similarity', 'N/A')}")
        
        # 显示AI描述的前50个字符
        ai_desc = mapped_product.get('product_desc', 'N/A')
        print(f"  product_desc: {ai_desc[:50]}{'...' if len(ai_desc) > 50 else ''}")
    else:
        print("  未找到匹配的商品")
        
    print("\n=== 演示完成 ===")
