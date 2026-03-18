import sys
import os

from chroma_manager.main import ChromaManager
from chroma_manager.utils.llm_client import QianfanClient
from chroma_manager.utils.config import CHROMA_DB_PATH, QIANFAN_ACCESS_TOKEN

# 初始化ChromaManager
chroma_manager = ChromaManager(persist_directory=CHROMA_DB_PATH)

chroma_manager.delete_collection("guangzhou")

# 原始文本
# raw_text = "故宫博物院是中国明清两代的皇家宫殿，旧称紫禁城，位于北京中轴线的中心，是中国古代宫廷建筑之精华。故宫是世界上现存规模最大、保存最为完整的木质结构古建筑之一，是第一批全国重点文物保护单位，1987年被联合国教科文组织列为世界文化遗产。"

# # 使用千问模型客户端（如果有配置）
# if QIANFAN_ACCESS_TOKEN:
#     print("使用千问模型客户端处理文档...")
    
#     # 初始化千问模型客户端
#     qianfan_client = QianfanClient()
    
#     # 处理并添加文档（带document_id）
#     print("处理并添加文档...")
#     doc_ids = chroma_manager.process_and_add_document("qianfan_test", raw_text, qianfan_client, document_id="doc_0001")
#     print(f"添加成功，文档ID：{doc_ids}")
    
#     # 查询文档
#     print("\n查询文档...")
#     results = chroma_manager.query_documents("qianfan_test", "故宫博物院")
#     print(f"查询结果：{results}")
    
#     # 列出所有集合
#     print("\n列出所有集合...")
#     collections = chroma_manager.list_collections()
#     print(f"集合列表：{collections}")
    
#     # 获取集合中的所有文档
#     print("\n获取集合中的所有文档...")
#     all_docs = chroma_manager.get_all_documents("qianfan_test")
#     print(f"文档数量：{len(all_docs.get('ids', []))}")
#     print(f"文档IDs：{all_docs.get('ids', [])}")
#     print(f"文档内容：{all_docs.get('documents', [])}")
#     print(f"文档元数据：{all_docs.get('metadatas', [])}")
    
#     # 删除测试集合
#     print("\n删除测试集合...")
#     chroma_manager.delete_collection("qianfan_test")
#     print("删除完成")
# else:
#     print("请先配置千问模型的环境变量（QIANFAN_ACCESS_TOKEN、QIANFAN_BASE_URL、LLM_MODEL_NAME）")

