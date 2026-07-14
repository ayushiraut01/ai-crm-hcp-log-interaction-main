import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from app.database import get_db
from app import models, schemas
from app.agent.graph import agent_graph

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=schemas.ChatResponse)
def chat(payload: schemas.ChatRequest, db: Session = Depends(get_db)):
    config = {"configurable": {"thread_id": payload.session_id}}

    # Persist the inbound user message.
    db.add(models.ChatMessage(session_id=payload.session_id, role="user", content=payload.message))
    db.commit()

    result = agent_graph.invoke({"messages": [HumanMessage(content=payload.message)]}, config=config)

    messages = result["messages"]
    final_ai_message = next((m for m in reversed(messages) if isinstance(m, AIMessage)), None)
    reply_text = final_ai_message.content if final_ai_message else "Sorry, I couldn't process that."

    tool_calls_used = []
    interaction_out = None
    for m in messages:
        if isinstance(m, ToolMessage):
            tool_calls_used.append(m.name)
            try:
                parsed = json.loads(m.content) if isinstance(m.content, str) else m.content
            except (json.JSONDecodeError, TypeError):
                parsed = None
            if isinstance(parsed, dict) and "interaction" in parsed:
                interaction_out = parsed["interaction"]

    db.add(models.ChatMessage(session_id=payload.session_id, role="assistant", content=reply_text))
    db.commit()

    return schemas.ChatResponse(
        session_id=payload.session_id,
        reply=reply_text,
        interaction=interaction_out,
        tool_calls=tool_calls_used,
    )
