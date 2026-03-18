import re
import string
from chroma_manager.utils.config import CHUNK_SIZE

class DataCleaner:
    """数据清洗类，用于处理粗文本"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """清洗文本
        
        Args:
            text: 原始文本
            
        Returns:
            清洗后的文本
        """
        if not text:
            return ""

        # 1. 替换非法字符为空格
        # 保留：中文、英文、数字、中文标点、常用英文标点、旅游高频符号(￥, %, -, /, ·)以及换行符(\n)
        pattern = r'[^\u4e00-\u9fa5a-zA-Z0-9，。！？；："（）【】《》、\.\,\?\!\:\'\"\(\)\[\]\/\-\%\￥\·\n]+'
        text = re.sub(pattern, ' ', text)
        
        # 2. 清理多余的空白字符，但保留换行符
        # 将连续的空格或制表符替换为单空格
        text = re.sub(r'[ \t]+', ' ', text)
        
        # 将连续三个及以上的换行符统一为两个换行符（规范段落间距）
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # 3. 去除首尾空白（包括首尾的换行符）
        text = text.strip()
        
        return text
    
    @staticmethod
    def split_into_chunks(text: str, chunk_size: int = CHUNK_SIZE) -> list:
        """将文本分割成 chunks
        
        Args:
            text: 清洗后的文本
            chunk_size: 每个 chunk 的大小
            
        Returns:
            chunks 列表
        """
        chunks = []
        for i in range(0, len(text), chunk_size):
            chunk = text[i:i+chunk_size]
            if chunk:
                chunks.append(chunk)
        return chunks