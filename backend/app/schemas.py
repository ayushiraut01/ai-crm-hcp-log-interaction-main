from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class MaterialSchema(BaseModel):
    name: str


class SampleSchema(BaseModel):
    name: str
    quantity: int = 1


class InteractionCreate(BaseModel):
    hcp_name: str
    interaction_type: str = "Meeting"
    interaction_date: Optional[str] = None
    interaction_time: Optional[str] = None
    attendees: List[str] = []
    topics_discussed: Optional[str] = None
    sentiment: str = "Neutral"
    materials: List[MaterialSchema] = []
    samples: List[SampleSchema] = []
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    source: str = "form"


class InteractionUpdate(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    interaction_date: Optional[str] = None
    interaction_time: Optional[str] = None
    attendees: Optional[List[str]] = None
    topics_discussed: Optional[str] = None
    sentiment: Optional[str] = None
    materials: Optional[List[MaterialSchema]] = None
    samples: Optional[List[SampleSchema]] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None


class InteractionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    hcp_name: str
    interaction_type: str
    interaction_date: Optional[str] = None
    interaction_time: Optional[str] = None
    attendees: List[str] = []
    topics_discussed: Optional[str] = None
    sentiment: str
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    ai_suggested_followups: List[str] = []
    source: str


class HCPOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    specialty: Optional[str] = None
    hospital: Optional[str] = None


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    interaction: Optional[InteractionOut] = None
    tool_calls: List[str] = []
