import re
from bs4 import BeautifulSoup

def parse_content_to_dict_v2(content: str) -> dict:
    """
    将包含HTML表格的content字符串解析为字典
    """
    print("=== 开始解析内容 ===")
    print(f"原始内容长度: {len(content)}")
    
    # 移除换行符以便更好地处理
    content = content.replace('\n', '').replace('\r', '')
    print(f"处理后内容长度: {len(content)}")
    
    # 使用BeautifulSoup解析HTML表格
    soup = BeautifulSoup(content, 'html.parser')
    table = soup.find('table')
    
    if not table:
        print("未找到表格")
        return {}
    
    print("找到表格")
    result = {}
    
    # 查找所有的tr元素（表格行）
    rows = table.find_all('tr')
    print(f"找到 {len(rows)} 行")
    
    # 跳过标题行，从第二行开始处理
    for i, row in enumerate(rows[1:]):
        print(f"处理第 {i+1} 行:")
        cells = row.find_all(['td', 'th'])
        print(f"  找到 {len(cells)} 个单元格")
        if len(cells) >= 2:
            # 第一个单元格是字段名，第二个是字段值
            field_name = cells[0].get_text(strip=True)
            field_value = cells[1].get_text(strip=True)
            print(f"  字段名: '{field_name}', 字段值: '{field_value}'")
            result[field_name] = field_value
        else:
            print(f"  单元格数量不足: {len(cells)}")
    
    print(f"解析结果: {result}")
    return result


def map_data_v2(data: dict) -> list:
    """
    处理新的数据格式，提取并解析商品信息
    """
    print("=== 开始映射数据 ===")
    city = data.get("city", "")
    print(f"目标城市: {city}")
    
    input_data = data.get("input", {}).get("chunks", [])
    print(f"输入数据块数量: {len(input_data)}")
    
    products = []
    for i, chunk in enumerate(input_data):
        print(f"\n--- 处理第 {i+1} 个数据块 ---")
        content = chunk.get("content", "")
        print(f"内容长度: {len(content)}")
        
        parsed_data = parse_content_to_dict_v2(content)
        print(f"解析后的数据: {parsed_data}")
        
        # 检查是否存在"城市"字段
        if "城市" in parsed_data:
            city_value = parsed_data["城市"]
            print(f"城市字段值: {city_value}")
            city_list = [c.strip() for c in city_value.split(",")]
            print(f"城市列表: {city_list}")
            
            # 检查目标城市是否在支持的城市列表中（使用更宽松的匹配）
            city_match = False
            for supported_city in city_list:
                # 检查目标城市是否是支持城市的一部分
                if city in supported_city or supported_city in city:
                    city_match = True
                    break
            
            if city_match:
                print(f"匹配成功! {city} 与列表中的城市匹配")
                # 添加文档ID和其他有用信息
                parsed_data["document_id"] = chunk.get("document_id", "")
                parsed_data["similarity"] = chunk.get("similarity", "")
                products.append(parsed_data)
            else:
                print(f"匹配失败! {city} 与列表中的城市都不匹配")
        else:
            print("未找到'城市'字段")
                
    print(f"最终产品列表: {products}")
    return products


# 测试新函数的示例数据
test_data = {
  "city": "深圳",
  "input": {
    "chunks": [
      {
        "content": "<table><caption>商品信息</caption><tr><th>fieldName</th><th>fieldValue</th></tr><tr><td>商品ID</td><td>643</td></tr><tr><td>商品名称</td><td>烟机清洗（半拆洗）</td></tr><tr><td>分类名称</td><td>油烟机清洗</td></tr><tr><td>价格</td><td>188</td></tr><tr><td>AI描述</td><td>卖点\n 1、深层去油污\n 2、高温蒸汽洗\n 3、使用寿命长\n \n 痛点\n 油烟机不深度清洁 影响身体健康\n 1、重油污难清洁\n 2、噪音变大\n 3、吸力差 油烟味道大\n \n 服务步骤\n 六步标准化服务，为您轻松解决难题\n 1、清洗前准备\n 2、验机*\n 3、安装烟机防护罩\n 4、清洗烟机内腔及附件\n 5、表面擦拭\n 6、用户验收\n \n 服务承诺\n 好风好水 您身边的家电管家：\n 自营团队 杜绝服务外包\n 培训考核 严格认证上岗\n 专业服务工程师 健康有保障\n 标准化服务操作 效果看得见\n 五重保障 安心守护 ：\n 先安检后清洗、30天质保、不满意重洗、90分钟最低服务时长保障、不按标准收费双倍赔</td></tr><tr><td>城市</td><td>惠州市,深圳市</td></tr></table>\n",
        "content_ltks": "tabl caption 商品信息 caption tr th fieldnam thth fieldvalu thtr tr td 商品 id td td 643 td tr tr td 商品名称 td td 烟机 清洗 半 拆洗 td tr tr td 分类 名称 td td 油烟机 清洗 td tr tr td 价格 td td 188 td tr tr td ai 描述 td td 卖点 1 深层 去 油污 2 高温 蒸汽 洗 3 使用寿命 长 痛点 油烟机 不 深度 清洁 影响 身体健康 1 重 油污 难 清洁 2 噪音 变大 3 吸力 差 油烟味 道大 服务 步骤 六步 标准化 服务 为 您 轻松 解决 难题 1 清洗 前 准备 2 验 机 3 安装 烟机 防护罩 4 清洗 烟机 内腔 及 附件 5 表面 擦拭 6 用户 验收 服务 承诺 好 风 好水 您 身边 的 家电 管家 自营 团队 杜绝 服务外包 培训 考核 严格 认证 上岗 专业 服务 工程师 健康 有 保障 标准化 服务 操作 效果 看得见 五重 保障 安心 守护 先 安检 后 清洗 30 天 质保 不 满意 重 洗 90 分钟 最低 服务 时长 保障 不 按 标准 收费 双倍 赔 td tr tr td 城市 td td 惠州市 深圳市 td tr tabl",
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

if __name__ == "__main__":
    # 测试新函数
    print("=== 测试新的解析函数 ===")
    result = map_data_v2(test_data)
    print(f"\n最终结果: {result}")
