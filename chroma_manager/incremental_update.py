import os
import json
import time
import sys


from chroma_manager.main import ChromaManager
from chroma_manager.utils.llm_client import QianfanClient
from chroma_manager.utils.config import CHROMA_DB_PATH, QIANFAN_ACCESS_TOKEN

class IncrementalUpdater:
    """增量更新文档到Chroma数据库"""
    
    def __init__(self, docs_dir, processed_files_path, collection_name="guangzhou"):
        """初始化增量更新器
        
        Args:
            docs_dir: 文档目录
            processed_files_path: 已处理文件记录路径
            collection_name: 集合名称
        """
        self.docs_dir = docs_dir
        self.processed_files_path = processed_files_path
        self.collection_name = collection_name
        self.chroma_manager = ChromaManager(persist_directory=CHROMA_DB_PATH)
        self.processed_files = self._load_processed_files()
    
    def _load_processed_files(self):
        """加载已处理文件记录"""
        if os.path.exists(self.processed_files_path):
            with open(self.processed_files_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _save_processed_files(self):
        """保存已处理文件记录"""
        with open(self.processed_files_path, 'w', encoding='utf-8') as f:
            json.dump(self.processed_files, f, indent=2, ensure_ascii=False)
    
    def _should_process_file(self, file_path):
        """判断文件是否需要处理
        
        Args:
            file_path: 文件路径
            
        Returns:
            bool: 是否需要处理
        """
        file_name = os.path.basename(file_path)
        # 只处理doc_开头的文件
        if not file_name.startswith('doc_'):
            return False
        
        # 检查文件是否已处理或已修改
        if file_name not in self.processed_files:
            return True
        
        # 检查文件修改时间
        current_mtime = os.path.getmtime(file_path)
        if current_mtime > self.processed_files[file_name]:
            return True
        
        return False
    
    def process_files(self):
        """处理文档文件"""
        if not QIANFAN_ACCESS_TOKEN:
            print("请先配置千问模型的环境变量（QIANFAN_ACCESS_TOKEN、QIANFAN_BASE_URL、LLM_MODEL_NAME）")
            return
        
        # 初始化千问模型客户端
        qianfan_client = QianfanClient()
        
        # 扫描文档目录
        processed_count = 0
        for file_name in os.listdir(self.docs_dir):
            file_path = os.path.join(self.docs_dir, file_name)
            
            # 只处理文件
            if not os.path.isfile(file_path):
                continue
            
            # 检查是否需要处理
            if not self._should_process_file(file_path):
                continue
            
            print(f"处理文件: {file_name}")
            
            # 读取文件内容
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 处理并添加文档
                document_id = os.path.splitext(file_name)[0]  # 使用文件名（不含扩展名）作为document_id
                doc_ids = self.chroma_manager.process_and_add_document(
                    self.collection_name, 
                    content, 
                    qianfan_client, 
                    document_id=document_id
                )
                
                print(f"  添加成功，文档ID：{doc_ids}")
                
                # 更新已处理文件记录
                self.processed_files[file_name] = time.time()
                self._save_processed_files()
                
                processed_count += 1
            except Exception as e:
                print(f"  处理失败: {e}")
        
        print(f"\n处理完成，共处理 {processed_count} 个文件")

if __name__ == "__main__":
    # 配置路径
    docs_dir = os.path.join(os.path.dirname(__file__), 'docs')
    processed_files_path = os.path.join(docs_dir, '.processed_files.json')
    
    # 运行增量更新
    updater = IncrementalUpdater(docs_dir, processed_files_path)
    updater.process_files()
