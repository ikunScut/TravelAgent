from langchain.tools import tool
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from config.metadata_config import PRIMARY_CATEGORIES

# 初始化向量存储
def init_vector_store():
    # 创建嵌入模型
    embeddings = HuggingFaceEmbeddings(model_name="./model/bge-large-zh-v1___5")
    
    # 创建Chroma向量存储
    vector_store = Chroma(
        persist_directory="./chroma_db",
        embedding_function=embeddings,
        collection_name="guangzhou"
    )
    return vector_store

# 初始化向量存储实例
vector_store = init_vector_store()

@tool
def rag_query(query: str, category: str = None):
    """Retrieve travel-related information such as ticket prices, opening hours, and tourist attractions details to help answer user queries.
    
    Args:
        query: The search query in Chinese
        category: Optional category filter. Must be one of: "自然风光", "历史人文", "城市观光", "住宿", "餐饮". 
                  If not provided, all categories will be searched.
    """
    # 构建过滤条件
    filter_dict = {}
    if category and category in PRIMARY_CATEGORIES:
        filter_dict["category"] = category
    
    # 从向量存储中检索相关文档
    results = vector_store.similarity_search(
        query, 
        k=3,
        # filter=filter_dict if filter_dict else None
    )
    
    # 格式化检索结果
    retrieved_info = ""
    for i, doc in enumerate(results):
        retrieved_info += f"Document {i+1}:\n"
        retrieved_info += f"Content: {doc.page_content}\n"
        if doc.metadata:
            retrieved_info += f"Metadata: {doc.metadata}\n"
        retrieved_info += "\n"
    
    return retrieved_info
