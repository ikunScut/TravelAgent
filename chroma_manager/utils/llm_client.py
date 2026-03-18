from langchain_openai import ChatOpenAI
from chroma_manager.utils.config import QIANFAN_ACCESS_TOKEN, QIANFAN_BASE_URL, LLM_MODEL_NAME

class QianfanClient:
    """千问模型客户端"""
    
    def __init__(self):
        """初始化千问模型客户端"""
        self.client = ChatOpenAI(
            api_key=QIANFAN_ACCESS_TOKEN,
            base_url=QIANFAN_BASE_URL,
            model=LLM_MODEL_NAME,
            default_headers={"Content-Type": "application/json"},
            temperature=0.1
        )
    
    def generate(self, prompt: str) -> str:
        """生成LLM响应
        
        Args:
            prompt: 提示词
            
        Returns:
            LLM响应
        """
        response = self.client.invoke(prompt)
        return response.content