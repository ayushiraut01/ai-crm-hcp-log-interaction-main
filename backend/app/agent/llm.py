"""
LLM access layer for the LangGraph agent.

Per the assignment spec we use Groq (https://console.groq.com/docs/models):
  - Primary model: gemma2-9b-it
  - Context/fallback model: llama-3.3-70b-versatile (used if the primary call
    fails, e.g. rate limit, or if a task needs a larger-context model)
"""
from langchain_groq import ChatGroq

from app.config import settings


def _build_llm(model_name: str, temperature: float = 0.2) -> ChatGroq:
    return ChatGroq(
        model=model_name,
        temperature=temperature,
        api_key=settings.GROQ_API_KEY,
    )


primary_llm = _build_llm(settings.GROQ_MODEL)
fallback_llm = _build_llm(settings.GROQ_FALLBACK_MODEL)


def get_llm_with_fallback():
    """
    Returns the primary LLM, configured with `with_fallbacks` so LangChain
    automatically retries on the larger llama-3.3-70b-versatile model if the
    gemma2-9b-it call errors out (rate limit, timeout, etc.).
    """
    return primary_llm.with_fallbacks([fallback_llm])
