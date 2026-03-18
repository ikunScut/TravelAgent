import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from app.tools.math import add, multiply, divide
from app.tools.rag import rag_query
from app.tools.weather import get_weather
from app.tools.train import get_train_tickets
from app.tools.date import get_current_date, get_date_offset
from app.tools.route import get_route_duration
from app.tools.tsp import solve_tsp_with_time_windows


ALL_TOOLS = [add, multiply, divide, rag_query, get_weather, get_train_tickets, get_current_date, get_date_offset, get_route_duration, solve_tsp_with_time_windows]

TOOLS_BY_NAME = {t.name: t for t in ALL_TOOLS}

load_dotenv()

access_token = os.getenv("QIANFAN_ACCESS_TOKEN")
base_url = os.getenv("QIANFAN_BASE_URL")
model_name = os.getenv("LLM_MODEL_NAME")

def get_model():
    model = ChatOpenAI(
        api_key=access_token,
        base_url=base_url,
        model=model_name,
        default_headers={"Content-Type": "application/json"},
        temperature=0.1
    )
    return model.bind_tools(ALL_TOOLS)