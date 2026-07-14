from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app import crud, schemas

router = APIRouter(prefix="/api/hcp", tags=["hcp"])


@router.get("/search", response_model=list[schemas.HCPOut])
def search_hcp(q: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    return crud.search_hcps(db, q)
