from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app import models


def get_or_create_hcp(db: Session, name: str) -> models.HCP:
    hcp = db.query(models.HCP).filter(models.HCP.name.ilike(name)).first()
    if hcp:
        return hcp
    hcp = models.HCP(name=name)
    db.add(hcp)
    db.commit()
    db.refresh(hcp)
    return hcp


def search_hcps(db: Session, query: str, limit: int = 10):
    like = f"%{query}%"
    return (
        db.query(models.HCP)
        .filter(or_(models.HCP.name.ilike(like), models.HCP.hospital.ilike(like)))
        .limit(limit)
        .all()
    )


def create_interaction(db: Session, data: dict) -> models.Interaction:
    materials = data.pop("materials", []) or []
    samples = data.pop("samples", []) or []

    hcp = get_or_create_hcp(db, data.get("hcp_name", "Unknown HCP"))
    interaction = models.Interaction(hcp_id=hcp.id, **data)
    db.add(interaction)
    db.flush()  # get interaction.id before adding children

    for m in materials:
        name = m["name"] if isinstance(m, dict) else m
        db.add(models.MaterialShared(interaction_id=interaction.id, name=name))

    for s in samples:
        if isinstance(s, dict):
            db.add(models.SampleDistributed(interaction_id=interaction.id, name=s["name"], quantity=s.get("quantity", 1)))
        else:
            db.add(models.SampleDistributed(interaction_id=interaction.id, name=s, quantity=1))

    db.commit()
    db.refresh(interaction)
    return interaction


def get_interaction(db: Session, interaction_id: str) -> Optional[models.Interaction]:
    return db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()


def list_interactions(db: Session, limit: int = 50):
    return (
        db.query(models.Interaction)
        .order_by(models.Interaction.created_at.desc())
        .limit(limit)
        .all()
    )


def update_interaction(db: Session, interaction_id: str, updates: dict) -> Optional[models.Interaction]:
    interaction = get_interaction(db, interaction_id)
    if not interaction:
        return None

    materials = updates.pop("materials", None)
    samples = updates.pop("samples", None)

    for key, value in updates.items():
        if value is not None and hasattr(interaction, key):
            setattr(interaction, key, value)

    if materials is not None:
        interaction.materials.clear()
        db.flush()
        for m in materials:
            name = m["name"] if isinstance(m, dict) else m
            db.add(models.MaterialShared(interaction_id=interaction.id, name=name))

    if samples is not None:
        interaction.samples.clear()
        db.flush()
        for s in samples:
            if isinstance(s, dict):
                db.add(models.SampleDistributed(interaction_id=interaction.id, name=s["name"], quantity=s.get("quantity", 1)))
            else:
                db.add(models.SampleDistributed(interaction_id=interaction.id, name=s, quantity=1))

    db.commit()
    db.refresh(interaction)
    return interaction


def to_out_dict(interaction: models.Interaction) -> dict:
    """Serialize an Interaction ORM object into the flat dict shape schemas.InteractionOut expects."""
    return {
        "id": interaction.id,
        "hcp_name": interaction.hcp_name,
        "interaction_type": interaction.interaction_type,
        "interaction_date": interaction.interaction_date,
        "interaction_time": interaction.interaction_time,
        "attendees": interaction.attendees or [],
        "topics_discussed": interaction.topics_discussed,
        "sentiment": interaction.sentiment,
        "outcomes": interaction.outcomes,
        "follow_up_actions": interaction.follow_up_actions,
        "ai_suggested_followups": interaction.ai_suggested_followups or [],
        "source": interaction.source,
    }
