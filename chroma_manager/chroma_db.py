import chromadb
from typing import List, Dict, Any
from chroma_manager.utils.config import CHROMA_DB_PATH
from chromadb.utils import embedding_functions

class ChromaDBManager:
    """Chroma数据库管理类"""
    
    def __init__(self, persist_directory: str = CHROMA_DB_PATH):
        """初始化Chroma数据库
        
        Args:
            persist_directory: 数据库持久化目录
        """
        self.client = chromadb.PersistentClient(path=persist_directory)
    
    def get_collection(self, collection_name: str) -> chromadb.Collection:
        """获取或创建集合
        
        Args:
            collection_name: 集合名称
            
        Returns:
            集合实例
        """
        # 使用自定义嵌入模型
        embedding_model_path = "./model/bge-large-zh-v1___5"
        custom_embedding = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=embedding_model_path
        )
        return self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=custom_embedding
        )
    
    def add_documents(self, collection_name: str, documents: List[str], metadatas: List[Dict[str, Any]], ids: List[str]) -> None:
        """添加文档到集合
        
        Args:
            collection_name: 集合名称
            documents: 文档列表
            metadatas: 元数据列表
            ids: 文档ID列表
        """
        collection = self.get_collection(collection_name)
        collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
    
    def query(self, collection_name: str, query_texts: List[str], n_results: int = 5, where: Dict[str, Any] = None) -> Dict[str, Any]:
        """查询文档
        
        Args:
            collection_name: 集合名称
            query_texts: 查询文本列表
            n_results: 返回结果数量
            where: 元数据过滤条件
            
        Returns:
            查询结果
        """
        collection = self.get_collection(collection_name)
        return collection.query(
            query_texts=query_texts,
            n_results=n_results,
            where=where
        )
    
    def update_document(self, collection_name: str, document_id: str, document: str = None, metadata: Dict[str, Any] = None) -> None:
        """更新文档
        
        Args:
            collection_name: 集合名称
            document_id: 文档ID
            document: 新文档内容
            metadata: 新元数据
        """
        collection = self.get_collection(collection_name)
        collection.update(
            ids=[document_id],
            documents=[document] if document else None,
            metadatas=[metadata] if metadata else None
        )
    
    def delete_document(self, collection_name: str, document_id: str) -> None:
        """删除文档
        
        Args:
            collection_name: 集合名称
            document_id: 文档ID
        """
        collection = self.get_collection(collection_name)
        collection.delete(ids=[document_id])
    
    def list_collections(self) -> List[chromadb.Collection]:
        """列出所有集合
        
        Returns:
            集合列表
        """
        return self.client.list_collections()
    
    def delete_collection(self, collection_name: str) -> None:
        """删除集合
        
        Args:
            collection_name: 集合名称
        """
        self.client.delete_collection(name=collection_name)
    
    def get_all_documents(self, collection_name: str) -> Dict[str, Any]:
        """获取集合中的所有文档
        
        Args:
            collection_name: 集合名称
            
        Returns:
            所有文档的信息，包含documents、metadatas和ids
        """
        collection = self.get_collection(collection_name)
        # 使用get方法获取所有文档，通过limit参数设置一个较大的值
        # 注意：这种方法可能不适用于非常大的集合
        return collection.get(limit=10000)