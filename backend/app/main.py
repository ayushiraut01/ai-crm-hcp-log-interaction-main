from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.config import settings
from app.routers import interactions, hcp, chat
from app import models  # noqa: F401  (ensures models are registered on Base before create_all)

app = FastAPI(
    title="AI-First CRM - HCP Module API",
    description="Backend for the Log HCP Interaction screen: structured form CRUD + "
                "LangGraph/Groq conversational agent.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@app.get("/api/health")
def health():
    return {"status": "ok"}


app.include_router(interactions.router)
app.include_router(hcp.router)
app.include_router(chat.router)
