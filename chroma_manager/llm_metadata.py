from typing import List, Dict, Any
import json
from config.metadata_config import PRIMARY_CATEGORIES, TAGS_POOL

class LLM_Metadata:
    """LLM元数据处理类，用于为每个chunk生成元数据标签"""
    
    # 一级分类（从统一配置导入）
    PRIMARY_CATEGORIES = PRIMARY_CATEGORIES
    
    # 标签池（从统一配置导入）
    TAGS_POOL = TAGS_POOL
    
    @staticmethod
    def generate_prompt(chunk: str) -> str:
        """生成LLM提示词
        
        Args:
            chunk: 文本chunk
            
        Returns:
            提示词字符串
        """
        categories_str = ", ".join(f"\"{c}\"" for c in LLM_Metadata.PRIMARY_CATEGORIES)
        tags_str = ", ".join(f"\"{t}\"" for t in LLM_Metadata.TAGS_POOL)
        
        prompt = f"""
请分析以下文本，完成以下任务：
1. 从一级分类中选择最适合的一个分类
一级分类：[{categories_str}]

2. 从标签池中选择最适合的标签（可以选择多个）
标签池：[{tags_str}]

文本：
{chunk}

请输出一个JSON格式的对象，包含两个字段：
- "category": 所选的一级分类
- "tags": 所选标签的数组

例如：{{"category": "历史人文", "tags": ["博物馆", "网红打卡"]}}
只输出JSON对象，不要输出其他内容。
"""
        
        return prompt
    
    @staticmethod
    def extract_metadata(chunk: str, llm_response: str) -> Dict[str, Any]:
        """从LLM响应中提取元数据
        
        Args:
            chunk: 文本chunk
            llm_response: LLM的响应
            
        Returns:
            包含分类和标签的元数据字典
        """
        try:
            # 清理响应，去除可能的前缀和后缀
            cleaned_response = llm_response.strip()
            
            # 尝试提取JSON部分（如果响应包含其他文本）
            if cleaned_response:
                # 找到JSON的开始和结束位置
                start_idx = cleaned_response.find('{')
                end_idx = cleaned_response.rfind('}')
                
                if start_idx != -1 and end_idx != -1 and start_idx < end_idx:
                    json_str = cleaned_response[start_idx:end_idx+1]
                    # 解析JSON响应
                    metadata = json.loads(json_str)
                    
                    # 验证分类是否在一级分类列表中
                    if "category" in metadata and metadata["category"] in LLM_Metadata.PRIMARY_CATEGORIES:
                        category = metadata["category"]
                    else:
                        category = ""
                    
                    # 验证标签是否在标签池中
                    if "tags" in metadata:
                        valid_tags = [tag for tag in metadata["tags"] if tag in LLM_Metadata.TAGS_POOL]
                    else:
                        valid_tags = []
                    
                    return {"category": category, "tags": valid_tags}
            
            # 如果没有找到有效的JSON
            print(f"解析LLM响应失败: 未找到有效的JSON格式")
            return {"category": "", "tags": []}
        except Exception as e:
            print(f"解析LLM响应失败: {e}")
            return {"category": "", "tags": []}
    
    @staticmethod
    def get_metadata(chunk: str, llm_client: Any) -> Dict[str, Any]:
        """获取chunk的元数据
        
        Args:
            chunk: 文本chunk
            llm_client: LLM客户端实例
            
        Returns:
            包含分类和标签的元数据字典
        """
        prompt = LLM_Metadata.generate_prompt(chunk)
        
        # 调用LLM
        response = llm_client.generate(prompt)
        
        # 提取元数据
        metadata = LLM_Metadata.extract_metadata(chunk, response)
        
        return metadata