import uuid
from datetime import datetime

from sqlalchemy import (
    Column, String, Integer, Text, DateTime, ForeignKey, JSON
)
from sqlalchemy.orm import relationship

from app.database import Base


def gen_uuid() -> str:
    return str(uuid.uuid4())


class HCP(Base):
    """Healthcare Professional master record."""
    __tablename__ = "hcps"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    name = Column(String(255), nullable=False, index=True)
    specialty = Column(String(255), nullable=True)
    hospital = Column(String(255), nullable=True)
    contact_info = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    interactions = relationship("Interaction", back_populates="hcp")


class Interaction(Base):
    """A single logged HCP interaction (the 'Log HCP Interaction' record)."""
    __tablename__ = "interactions"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    hcp_id = Column(String(36), ForeignKey("hcps.id"), nullable=True)
    hcp_name = Column(String(255), nullable=False)  # denormalized for convenience
    interaction_type = Column(String(50), default="Meeting")
    interaction_date = Column(String(20), nullable=True)   # "YYYY-MM-DD"
    interaction_time = Column(String(10), nullable=True)   # "HH:MM"
    attendees = Column(JSON, default=list)                 # list[str]
    topics_discussed = Column(Text, nullable=True)
    sentiment = Column(String(20), default="Neutral")      # Positive/Neutral/Negative
    outcomes = Column(Text, nullable=True)
    follow_up_actions = Column(Text, nullable=True)
    ai_suggested_followups = Column(JSON, default=list)    # list[str]
    source = Column(String(20), default="form")            # "form" | "chat"

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")
    materials = relationship("MaterialShared", back_populates="interaction", cascade="all, delete-orphan")
    samples = relationship("SampleDistributed", back_populates="interaction", cascade="all, delete-orphan")


class MaterialShared(Base):
    __tablename__ = "materials_shared"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    interaction_id = Column(String(36), ForeignKey("interactions.id"), nullable=False)
    name = Column(String(255), nullable=False)

    interaction = relationship("Interaction", back_populates="materials")


class SampleDistributed(Base):
    __tablename__ = "samples_distributed"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    interaction_id = Column(String(36), ForeignKey("interactions.id"), nullable=False)
    name = Column(String(255), nullable=False)
    quantity = Column(Integer, default=1)

    interaction = relationship("Interaction", back_populates="samples")


class ChatMessage(Base):
    """Persisted chat turns for the conversational Log Interaction interface."""
    __tablename__ = "chat_messages"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    session_id = Column(String(64), index=True, nullable=False)
    role = Column(String(20), nullable=False)  # "user" | "assistant" | "tool"
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
