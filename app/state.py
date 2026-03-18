from langchain.messages import AnyMessage
from langchain_core import documents
from typing_extensions import TypedDict, Annotated
import operator

from dataclasses import dataclass
@dataclass
class Context:
    user_id: str

class MessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add] # add新旧数据
    llm_calls: int

    documents: list[str]
    