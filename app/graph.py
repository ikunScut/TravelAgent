from typing import Literal
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.store.postgres import PostgresStore 
from psycopg_pool import ConnectionPool
from app.state import MessagesState, Context
from app.nodes.agent import llm_call
from app.nodes.tools import tool_node
from dotenv import load_dotenv
import os

load_dotenv()

def should_continue(state: MessagesState) -> Literal["tool_node", END]:
    """Decide if we should continue the loop or stop based upon whether the LLM made a tool call"""

    messages = state["messages"]
    last_message = messages[-1]

    # If the LLM makes a tool call, then perform an action
    if last_message.tool_calls:
        return "tool_node"

    # Otherwise, we stop (reply to the user)
    return END

postgres_url = os.getenv("DB_URI")
pool = ConnectionPool(postgres_url, max_size=10, kwargs={"autocommit": True})
checkpointer = PostgresSaver(pool)
store = PostgresStore(pool)

# 显式调用 setup() 创建表
checkpointer.setup()
store.setup()

# checkpointer = InMemorySaver()

# Build workflow
agent_builder = StateGraph(MessagesState, context_schema=Context)

# Add nodes
agent_builder.add_node("llm_call", llm_call)
agent_builder.add_node("tool_node", tool_node)

# Add edges to connect nodes
agent_builder.add_edge(START, "llm_call")
agent_builder.add_conditional_edges(
    "llm_call",
    should_continue,
    ["tool_node", END]
)
agent_builder.add_edge("tool_node", "llm_call")

# Compile the agent
agent = agent_builder.compile(
    checkpointer=checkpointer,
    store=store
)
