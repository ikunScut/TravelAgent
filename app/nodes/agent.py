from langchain.messages import SystemMessage
from langchain_core.messages.utils import (trim_messages, count_tokens_approximately)
from app.utils.config import get_model
from langgraph.runtime import Runtime
from app.state import Context
import uuid

def llm_call(
    state: dict,
    runtime: Runtime[Context],
):
    """LLM decide whether to call a tool or not"""

    user_id = runtime.context.user_id
    namespace = ("memories", user_id)
    
    # Retrieve memories
    memories = runtime.store.search(namespace, query=str(state["messages"][-1].content))
    info = "\n".join([d.value["data"] for d in memories])
    
    system_msg = f"""你是一个专业的旅游助手，负责回答用户关于旅游的问题。
    你可以使用RAG工具来检索相关信息，请注意，优先使用提供的参考文档回答问题。如果文档中提供的信息不足以全面回答，请使用你的基础知识进行补充，并明确标注哪些信息来源于参考文档，哪些来源于你的内部知识。
    当问题有关于日期的时候，你应该先使用工具得到当前时间。
    当解决TSPTW问题时，不允许使用get_route_duration工具，你必须只使用solve_tsp_with_time_windows工具。\n用户信息：{info}"""
    
    # Store new memories if the user asks the model to remember
    last_message = state["messages"][-1]
    if "remember" in last_message.content.lower():
        memory = last_message.content
        runtime.store.put(namespace, str(uuid.uuid4()), {"data": memory})

    model_with_tools = get_model()

    # Trim messages for context truncation
    trimmed_messages = trim_messages(
        state["messages"],
        strategy="last",
        token_counter=count_tokens_approximately,
        max_tokens=100000,
        start_on="human",
        end_on=("human", "tool"),
    )

    response = model_with_tools.invoke(
        [SystemMessage(content=system_msg)] + trimmed_messages
    )

    return {
        "messages": [response],
        "llm_calls": state.get('llm_calls', 0) + 1
    }