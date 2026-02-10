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
from urllib.parse import urlencode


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


def ragflow_show_chunks_list(api_base_url, api_key, dataset_id, document_id, keywords=None, page=1, page_size=1024, chunk_id=None):
    """
    List chunks - 列出指定文档中的chunks
    
    Args:
        api_base_url (str): API基础URL，例如 "http://your-ragflow-server.com"
        api_key (str): API密钥，用于认证
        dataset_id (str): 数据集ID
        document_id (str): 文档ID
        keywords (str, optional): 用于匹配chunk内容的关键词
        page (int, optional): 指定显示chunks的页码，默认为1
        page_size (int, optional): 每页最大chunks数量，默认为1024
        chunk_id (str, optional): 要检索的chunk的ID
        
    Returns:
        dict: API响应结果
    """
    # 构建URL路径
    url_path = f"/api/v1/datasets/{dataset_id}/documents/{document_id}/chunks"
    
    # 构建查询参数
    params = {}
    if keywords:
        params['keywords'] = keywords
    if page:
        params['page'] = page
    if page_size:
        params['page_size'] = page_size
    if chunk_id:
        params['id'] = chunk_id
    
    # 构建完整URL
    url = api_base_url.rstrip('/') + url_path
    if params:
        url += '?' + urlencode(params)
    
    # 设置请求头
    headers = {
        'Authorization': f'Bearer {api_key}'
    }
    
    try:
        # 发送GET请求
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # 抛出HTTP错误
        
        # 返回JSON响应
        return response.json()
        
    except requests.exceptions.RequestException as e:
        print(f"请求失败: {e}")
        return {"error": str(e)}
    except ValueError as e:
        print(f"响应解析失败: {e}")
        return {"error": "Invalid JSON response"}


def ragflow_show_documents_list(api_base_url, api_key, dataset_id, keywords=None, page=1, page_size=1024, orderby=None, desc=None, document_id=None, document_name=None, create_time_from=None, create_time_to=None, suffix=None, run=None, just_docid=False):
    """
    List documents - 列出指定数据集中的文档
    GET /api/v1/datasets/{dataset_id}/documents?page={page}&page_size={page_size}&orderby={orderby}&desc={desc}&keywords={keywords}&id={document_id}&name={document_name}&create_time_from={timestamp}&create_time_to={timestamp}&suffix={file_suffix}&run={run_status}

    Lists documents in a specified dataset.

    Request
    Method: GET
    URL: /api/v1/datasets/{dataset_id}/documents?page={page}&page_size={page_size}&orderby={orderby}&desc={desc}&keywords={keywords}&id={document_id}&name={document_name}&create_time_from={timestamp}&create_time_to={timestamp}&suffix={file_suffix}&run={run_status}
    Headers:
    'content-Type: application/json'
    'Authorization: Bearer <YOUR_API_KEY>'
    Request examples
    A basic request with pagination:

    curl --request GET \
        --url http://{address}/api/v1/datasets/{dataset_id}/documents?page=1&page_size=10 \
        --header 'Authorization: Bearer <YOUR_API_KEY>'

    Request parameters
    dataset_id: (Path parameter)
    The associated dataset ID.
    keywords: (Filter parameter), string
    The keywords used to match document titles.
    page: (Filter parameter), integer Specifies the page on which the documents will be displayed. Defaults to 1.
    page_size: (Filter parameter), integer
    The maximum number of documents on each page. Defaults to 30.
    orderby: (Filter parameter), string
    The field by which documents should be sorted. Available options:
    create_time (default)
    update_time
    desc: (Filter parameter), boolean
    Indicates whether the retrieved documents should be sorted in descending order. Defaults to true.
    id: (Filter parameter), string
    The ID of the document to retrieve.
    create_time_from: (Filter parameter), integer
    Unix timestamp for filtering documents created after this time. 0 means no filter. Defaults to 0.
    create_time_to: (Filter parameter), integer
    Unix timestamp for filtering documents created before this time. 0 means no filter. Defaults to 0.
    suffix: (Filter parameter), array[string]
    Filter by file suffix. Supports multiple values, e.g., pdf, txt, and docx. Defaults to all suffixes.
    run: (Filter parameter), array[string]
    Filter by document processing status. Supports numeric, text, and mixed formats:
    Numeric format: ["0", "1", "2", "3", "4"]
    Text format: [UNSTART, RUNNING, CANCEL, DONE, FAIL]
    Mixed format: [UNSTART, 1, DONE] (mixing numeric and text formats)
    Status mapping:
    0 / UNSTART: Document not yet processed
    1 / RUNNING: Document is currently being processed
    2 / CANCEL: Document processing was cancelled
    3 / DONE: Document processing completed successfully
    4 / FAIL: Document processing failed
    Defaults to all statuses.
    Usage examples
    A request with multiple filtering parameters

    curl --request GET \
        --url 'http://{address}/api/v1/datasets/{dataset_id}/documents?suffix=pdf&run=DONE&page=1&page_size=10' \
        --header 'Authorization: Bearer <YOUR_API_KEY>'

    Response
    Success:

    {
        "code": 0,
        "data": {
            "docs": [
                {
                    "chunk_count": 0,
                    "create_date": "Mon, 14 Oct 2024 09:11:01 GMT",
                    "create_time": 1728897061948,
                    "created_by": "69736c5e723611efb51b0242ac120007",
                    "id": "3bcfbf8a8a0c11ef8aba0242ac120006",
                    "knowledgebase_id": "7898da028a0511efbf750242ac120005",
                    "location": "Test_2.txt",
                    "name": "Test_2.txt",
                    "parser_config": {
                        "chunk_token_count": 128,
                        "delimiter": "\n",
                        "layout_recognize": true,
                        "task_page_size": 12
                    },
                    "chunk_method": "naive",
                    "process_begin_at": null,
                    "process_duration": 0.0,
                    "progress": 0.0,
                    "progress_msg": "",
                    "run": "UNSTART",
                    "size": 7,
                    "source_type": "local",
                    "status": "1",
                    "thumbnail": null,
                    "token_count": 0,
                    "type": "doc",
                    "update_date": "Mon, 14 Oct 2024 09:11:01 GMT",
                    "update_time": 1728897061948
                }
            ],
            "total_datasets": 1
        }
    }
    """
    # 构建URL路径
    url_path = f"/api/v1/datasets/{dataset_id}/documents"
    
    # 构建查询参数
    params = {}
    
    # 添加基础分页参数
    if page is not None:
        params['page'] = page
    if page_size is not None:
        params['page_size'] = page_size
    
    # 添加可选参数
    if keywords:
        params['keywords'] = keywords
    if orderby:
        params['orderby'] = orderby
    if desc is not None:
        params['desc'] = str(desc).lower()  # 转换为小写字符串
    if document_id:
        params['id'] = document_id
    if document_name:
        params['name'] = document_name
    if create_time_from is not None:
        params['create_time_from'] = create_time_from
    if create_time_to is not None:
        params['create_time_to'] = create_time_to
    if suffix:
        # 如果suffix是列表，需要特殊处理
        if isinstance(suffix, list):
            params['suffix'] = ','.join(suffix)
        else:
            params['suffix'] = suffix
    if run:
        # 如果run是列表，需要特殊处理
        if isinstance(run, list):
            params['run'] = ','.join(str(item) for item in run)
        else:
            params['run'] = run
    
    # 构建完整URL
    url = api_base_url.rstrip('/') + url_path
    if params:
        # 手动构建查询字符串以处理特殊参数
        query_parts = []
        for key, value in params.items():
            if value is not None:
                # 对于列表类型的参数，我们已经处理过了
                query_parts.append(f"{key}={value}")
        if query_parts:
            url += '?' + '&'.join(query_parts)
    
    # 设置请求头
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}'
    }
    
    try:
        # 发送GET请求
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # 抛出HTTP错误
        
        # 返回JSON响应
        # return response.json()
        docs = response.json()['data']['docs']
        if just_docid:
            return [{'id': doc['id'], 'name':doc['name'], 'create_time':doc['create_time']} for doc in docs]
        else:
            return docs
        
    except requests.exceptions.RequestException as e:
        print(f"请求失败: {e}")
        return {"error": str(e)}
    except ValueError as e:
        print(f"响应解析失败: {e}")
        return {"error": "Invalid JSON response"}


def ragflow_delete_documents(api_base_url, api_key, dataset_id, document_ids=None):
    """
    Delete documents - 删除指定文档
    DELETE /api/v1/datasets/{dataset_id}/documents

    Deletes documents by ID.

    Request
    Method: DELETE
    URL: /api/v1/datasets/{dataset_id}/documents
    Headers:
        'Content-Type: application/json'
        'Authorization: Bearer <YOUR_API_KEY>'
    Body:
        "ids": list[string]
    Request example
        curl --request DELETE \
            --url http://{address}/api/v1/datasets/{dataset_id}/documents \
            --header 'Content-Type: application/json' \
            --header 'Authorization: Bearer <YOUR_API_KEY>' \
            --data '
            {
                "ids": ["id_1","id_2"]
            }'

    Request parameters
    dataset_id: (Path parameter)
    The associated dataset ID.
    "ids": (Body parameter), list[string]
    The IDs of the documents to delete. If it is not specified, all documents in the specified dataset will be deleted.
    Response
    Success:

        {
            "code": 0
        }.

    Failure:

        {
            "code": 102,
            "message": "You do not own the dataset 7898da028a0511efbf750242ac1220005."
        }

    Args:
        api_base_url (str): API基础URL
        api_key (str): API认证密钥
        dataset_id (str): 数据集ID
        document_ids (list[str], optional): 要删除的文档ID列表。如果未指定，则删除数据集中的所有文档

    Returns:
        dict: API响应结果
    """
    # 构建URL路径
    url_path = f"/api/v1/datasets/{dataset_id}/documents"
    
    # 构建完整URL
    url = api_base_url.rstrip('/') + url_path
    
    # 设置请求头
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}'
    }
    
    # 构建请求体
    data = {}
    if document_ids is not None:
        # 确保document_ids是列表格式
        if isinstance(document_ids, str):
            # 如果是单个ID，转换为列表
            data["ids"] = [document_ids]
        elif isinstance(document_ids, list):
            # 如果已经是列表，直接使用
            data["ids"] = document_ids
        else:
            # 其他情况，尝试转换为字符串再转为列表
            data["ids"] = [str(document_ids)]
    
    try:
        # 发送DELETE请求
        response = requests.delete(url, headers=headers, json=data)
        response.raise_for_status()  # 抛出HTTP错误
        
        # 返回JSON响应
        return response.json()
        
    except requests.exceptions.RequestException as e:
        print(f"请求失败: {e}")
        return {"error": str(e)}
    except ValueError as e:
        print(f"响应解析失败: {e}")
        return {"error": "Invalid JSON response"}

def filter_docs_by_create_time(docs, create_time_from, create_time_to):
    """
    Filter documents by create time
    Args:
        docs (list): 文档列表
        create_time_from (int): 创建时间起始时间
        create_time_to (int): 创建时间结束时间
    Returns:
        list: 过滤后的文档列表
    """
    # 将create_time_from和create_time_to转换为时间戳，例如2025-11-20转换为1737331200000
    create_time_from = int(time.mktime(time.strptime(create_time_from, "%Y-%m-%d"))) * 1000
    create_time_to = int(time.mktime(time.strptime(create_time_to, "%Y-%m-%d"))) * 1000
    return [doc for doc in docs if doc['create_time'] >= create_time_from and doc['create_time'] <= create_time_to]

def ragflow_delete_specified_docids(api_base_url, api_key, dataset_id, document_ids):
    """
        Delete specified documents
    """
    for document_id in document_ids:
        print(ragflow_delete_documents(api_base_url, api_key, dataset_id, document_id))
    
    # pass
# 使用示例
if __name__ == "__main__":
    # 测试环境调用示例
    # result = fetch_service_list(
    #     env='test',
    #     app_id='iotai',
    #     secret_key='your_secret_key_here',  # 替换为实际密钥
    #     payload={}  # 根据API要求提供请求体数据
    # )
    # print(result)
    
    # RAGFlow API调用示例
    # ragflow_result = ragflow_show_chunks_list(
    #     api_base_url="https://ipbuilder.aosmith-ailink.com/",
    #     api_key="ragflow-ZiYzdjZjcyODg2NjExZjA4ZTkwNGU4ZT",
    #     dataset_id="bca48402b94911f09c8b5ad34183e297",
    #     # document_id="your_document_id",
    #     # keywords="test",
    #     page=1,
    #     page_size=1024
    # )
    # print(ragflow_result)

    ragflow_result = ragflow_show_documents_list(
        api_base_url="https://ipbuilder.aosmith-ailink.com/",
        api_key="ragflow-ZiYzdjZjcyODg2NjExZjA4ZTkwNGU4ZT",
        dataset_id="bca48402b94911f09c8b5ad34183e297",
        page=1,
        page_size=1024,
        just_docid=True
    )
    # print(ragflow_result)
    filtered_docs = filter_docs_by_create_time(ragflow_result, "2025-11-05", "2025-11-06")
    print(filtered_docs)
    print(len(filtered_docs))
    ragflow_delete_specified_docids(
        api_base_url="https://ipbuilder.aosmith-ailink.com/",
        api_key="ragflow-ZiYzdjZjcyODg2NjExZjA4ZTkwNGU4ZT",
        dataset_id="bca48402b94911f09c8b5ad34183e297",
        document_ids=[doc['id'] for doc in filtered_docs]
    )