from typing import List, Dict, Any
from .data_cleaner import DataCleaner
from .llm_metadata import LLM_Metadata
from .chroma_db import ChromaDBManager
from chroma_manager.utils.config import CHROMA_DB_PATH
import uuid

class ChromaManager:
    """Chroma数据库管理主类"""
    
    def __init__(self, persist_directory: str = CHROMA_DB_PATH):
        """初始化ChromaManager
        
        Args:
            persist_directory: 数据库持久化目录
        """
        self.data_cleaner = DataCleaner()
        self.chroma_db = ChromaDBManager(persist_directory)
    
    def process_and_add_document(self, collection_name: str, raw_text: str, llm_client: Any, document_id: str = None) -> List[str]:
        """处理原始文本并添加到数据库
        
        Args:
            collection_name: 集合名称
            raw_text: 原始文本
            llm_client: LLM客户端实例
            document_id: 源文档ID，用于标识chunk所属的源文件
            
        Returns:
            添加的文档ID列表
        """
        # 清洗文本
        cleaned_text = self.data_cleaner.clean_text(raw_text)
        # 分割成chunks
        chunks = self.data_cleaner.split_into_chunks(cleaned_text)
        
        # 为每个chunk生成元数据
        documents = []
        metadatas = []
        ids = []
        
        for i, chunk in enumerate(chunks):
            # 获取元数据
            metadata_result = LLM_Metadata.get_metadata(chunk, llm_client)
            
            # 构建元数据
            metadata = {
                "category": metadata_result["category"],
                "tags": ",".join(metadata_result["tags"]),
                "chunk_index": i
            }
            
            # 如果提供了document_id，则添加到元数据中
            if document_id:
                metadata["document_id"] = document_id
            
            # 生成文档ID
            doc_id = str(uuid.uuid4())
            
            documents.append(chunk)
            metadatas.append(metadata)
            ids.append(doc_id)
        
        # 添加到数据库
        self.chroma_db.add_documents(collection_name, documents, metadatas, ids)
        
        return ids
    
    def query_documents(self, collection_name: str, query_text: str, n_results: int = 5, where: Dict[str, Any] = None) -> Dict[str, Any]:
        """查询文档
        
        Args:
            collection_name: 集合名称
            query_text: 查询文本
            n_results: 返回结果数量
            where: 元数据过滤条件
            
        Returns:
            查询结果
        """
        return self.chroma_db.query(collection_name, [query_text], n_results, where)
    
    def get_collection(self, collection_name: str):
        """获取集合
        
        Args:
            collection_name: 集合名称
            
        Returns:
            集合实例
        """
        return self.chroma_db.get_collection(collection_name)
    
    def list_collections(self) -> List:
        """列出所有集合
        
        Returns:
            集合列表
        """
        return self.chroma_db.list_collections()
    
    def delete_collection(self, collection_name: str) -> None:
        """删除集合
        
        Args:
            collection_name: 集合名称
        """
        self.chroma_db.delete_collection(collection_name)
    
    def get_all_documents(self, collection_name: str) -> Dict[str, Any]:
        """获取集合中的所有文档
        
        Args:
            collection_name: 集合名称
            
        Returns:
            所有文档的信息，包含documents、metadatas和ids
        """
        return self.chroma_db.get_all_documents(collection_name)