"""The shared State that flows through every node in the graph.

We use **Pydantic** models here. Unlike a plain TypedDict, Pydantic validates the
data at runtime: if a field is missing or has the wrong type, you get a clear
error before the graph even starts. Nodes read fields with attribute access
(`state.messages`) and set them the same way (`state.answer = ...`).
"""

from typing import Literal, Optional

from pydantic import BaseModel


class Message(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str


class State(BaseModel):
    messages: list[Message]                        # the conversation so far
    intent: Optional[                              # what the user wants
        Literal["spam", "product_query", "recommendation", "general"]
    ] = None
    products: Optional[list[dict]] = None          # products we looked up
    answer: Optional[str] = None                   # the final reply to the user
