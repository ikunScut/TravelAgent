import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 数据库配置
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH")


# 千问模型配置
QIANFAN_ACCESS_TOKEN = os.getenv("QIANFAN_ACCESS_TOKEN")
QIANFAN_BASE_URL = os.getenv("QIANFAN_BASE_URL")
LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME")

# 文本处理配置
CHUNK_SIZE = 10000