from typing import Annotated, TypedDict
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """State threaded through the LangGraph graph for one chat session.

    `messages` uses the `add_messages` reducer so each node can simply return
    the *new* message(s) to append rather than the whole history.
    """
    messages: Annotated[list, add_messages]
