def macop():
    data = {   
        "cursor": 10,
        "doc_results": None,
        "has_more": True,
        "search_id": "021762762182074fdbddc0300fff001ffffffff00001ec79e0136"
    }

    topn = 3
    sbu = "净水机"
    print(data["doc_results"])
    if data["doc_results"]:
        # docs = data.get("doc_results", [])
        docs = data["doc_results"]
        out = docs[:topn]
    else:
        # 当doc_results为None或空时，返回空列表
        out = []
    
    res = []
    # 确保out是列表类型再进行迭代
    if isinstance(out, list) and out:        
        for item in out:
            tmp = {}
            tmp["型号"] = "-1"
            tmp["描述"] = item["summary"]
            tmp["标题"] = item["title"]
            tmp["SBU名称"] = sbu
            tmp["来源"] = "[{}]({})".format(item["sitename"], item["url"])
            tmp["场景"] = "PROD"
            res.append(tmp)
    # 构建输出对象

    return res





if __name__ == "__main__":
    print(macop())