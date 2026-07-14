from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import crud, schemas

router = APIRouter(prefix="/api/interactions", tags=["interactions"])


@router.post("", response_model=schemas.InteractionOut)
def create_interaction(payload: schemas.InteractionCreate, db: Session = Depends(get_db)):
    data = payload.model_dump()
    interaction = crud.create_interaction(db, data)
    return crud.to_out_dict(interaction)


@router.get("", response_model=list[schemas.InteractionOut])
def list_interactions(db: Session = Depends(get_db)):
    interactions = crud.list_interactions(db)
    return [crud.to_out_dict(i) for i in interactions]


@router.get("/{interaction_id}", response_model=schemas.InteractionOut)
def get_interaction(interaction_id: str, db: Session = Depends(get_db)):
    interaction = crud.get_interaction(db, interaction_id)
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return crud.to_out_dict(interaction)


@router.put("/{interaction_id}", response_model=schemas.InteractionOut)
def update_interaction(interaction_id: str, payload: schemas.InteractionUpdate, db: Session = Depends(get_db)):
    updates = payload.model_dump(exclude_unset=True)
    interaction = crud.update_interaction(db, interaction_id, updates)
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return crud.to_out_dict(interaction)
