"""
Tools available to the LangGraph HCP-interaction agent.

Assignment requires a minimum of 5 tools, two of which must be:
  - log_interaction  : captures interaction data (uses the LLM for
                        summarization / entity extraction from free text)
  - edit_interaction : allows modification of already-logged data

We add four more tools that round out a realistic pharma-sales assistant:
  - search_hcp            : look up / disambiguate an HCP by name
  - summarize_voice_note   : turn a raw voice-note transcript into structured
                              "Topics Discussed" notes (the screenshot's
                              "Summarize from Voice Note" button)
  - analyze_sentiment      : infer HCP sentiment (Positive/Neutral/Negative)
                              from free-form text
  - suggest_followups      : generate "AI Suggested Follow-ups" (see the
                              bottom-left panel of the screenshot)
"""
import json
import re
from typing import Any, List, Optional, Union

from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from app.database import SessionLocal
from app import crud
from app.agent.llm import primary_llm


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _normalize_list_value(value: Optional[Union[List[str], str, Any]]) -> List[str]:
    """Convert a tool argument that may be a string or list into a normalized list."""
    if value is None:
        return []
    if isinstance(value, str):
        return [value] if value.strip() else []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return []


def _llm_json(system_prompt: str, user_prompt: str) -> dict:
    """Call the LLM and force-parse a JSON object out of its reply."""
    resp = primary_llm.invoke(
        [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
    )
    text = resp.content.strip()
    # Strip ```json ... ``` fences if the model added them.
    text = re.sub(r"^```(json)?|```$", "", text, flags=re.MULTILINE).strip()
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return {}
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return {}


EXTRACTION_SYSTEM_PROMPT = """You are a clinical-sales data extraction engine for a pharma CRM.
Extract structured fields from a field representative's free-text description of an
interaction with a Healthcare Professional (HCP). Return ONLY a JSON object with these keys:
hcp_name (string), interaction_type (one of "Meeting","Call","Email","Conference"),
attendees (list of strings), topics_discussed (string, concise summary),
materials (list of strings), samples (list of {"name": string, "quantity": int}),
sentiment (one of "Positive","Neutral","Negative"), outcomes (string), follow_up_actions (string).
If a field isn't mentioned, use a sensible empty default ("" or []). Do not invent facts not implied by the text.
"""


# ---------------------------------------------------------------------------
# Tool 1 (mandatory): Log Interaction
# ---------------------------------------------------------------------------

class LogInteractionInput(BaseModel):
    hcp_name: Optional[str] = Field(None, description="Name of the HCP involved, if known")
    raw_text: Optional[str] = Field(
        None,
        description="Free-text / conversational description of the interaction, e.g. "
                    "'Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure'. "
                    "When provided, the tool uses the LLM to extract structured fields automatically.",
    )
    interaction_type: Optional[str] = Field("Meeting", description="Meeting, Call, Email, or Conference")
    attendees: Optional[Union[List[str], str]] = None
    topics_discussed: Optional[str] = None
    sentiment: Optional[str] = Field("Neutral", description="Positive, Neutral, or Negative")
    materials: Optional[Union[List[str], str]] = None
    samples: Optional[Union[List[str], str]] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    interaction_date: Optional[str] = None
    interaction_time: Optional[str] = None


@tool("log_interaction", args_schema=LogInteractionInput)
def log_interaction(
    hcp_name: Optional[str] = None,
    raw_text: Optional[str] = None,
    interaction_type: Optional[str] = "Meeting",
    attendees: Optional[Union[List[str], str]] = None,
    topics_discussed: Optional[str] = None,
    sentiment: Optional[str] = "Neutral",
    materials: Optional[Union[List[str], str]] = None,
    samples: Optional[Union[List[str], str]] = None,
    outcomes: Optional[str] = None,
    follow_up_actions: Optional[str] = None,
    interaction_date: Optional[str] = None,
    interaction_time: Optional[str] = None,
):
    """Log a new HCP interaction into the CRM. If `raw_text` (a natural-language
    description typed or spoken in the chat panel) is given, the LLM extracts
    HCP name, topics, sentiment, materials, samples, outcomes and follow-ups
    from it automatically -- the caller does not need to pre-parse anything."""
    extracted = {}
    if raw_text:
        extracted = _llm_json(EXTRACTION_SYSTEM_PROMPT, raw_text)

    normalized_attendees = _normalize_list_value(attendees or extracted.get("attendees"))
    normalized_materials = _normalize_list_value(materials or extracted.get("materials"))
    normalized_samples = _normalize_list_value(samples or extracted.get("samples"))

    data = {
        "hcp_name": hcp_name or extracted.get("hcp_name") or "Unknown HCP",
        "interaction_type": interaction_type or extracted.get("interaction_type") or "Meeting",
        "attendees": normalized_attendees,
        "topics_discussed": topics_discussed or extracted.get("topics_discussed") or raw_text or "",
        "sentiment": sentiment or extracted.get("sentiment") or "Neutral",
        "materials": [{"name": m} for m in normalized_materials],
        "samples": [{"name": s, "quantity": 1} for s in normalized_samples],
        "outcomes": outcomes or extracted.get("outcomes") or "",
        "follow_up_actions": follow_up_actions or extracted.get("follow_up_actions") or "",
        "interaction_date": interaction_date,
        "interaction_time": interaction_time,
        "source": "chat" if raw_text else "form",
    }
    data["samples"] = data["samples"] or []

    db = SessionLocal()
    try:
        interaction = crud.create_interaction(db, data)
        return json.dumps({"status": "success", "interaction": crud.to_out_dict(interaction)})
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 2 (mandatory): Edit Interaction
# ---------------------------------------------------------------------------

class EditInteractionInput(BaseModel):
    interaction_id: str = Field(..., description="ID of the interaction to modify")
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    attendees: Optional[Union[List[str], str]] = None
    topics_discussed: Optional[str] = None
    sentiment: Optional[str] = None
    materials: Optional[Union[List[str], str]] = None
    samples: Optional[Union[List[str], str]] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None


@tool("edit_interaction", args_schema=EditInteractionInput)
def edit_interaction(
    interaction_id: str,
    hcp_name: Optional[str] = None,
    interaction_type: Optional[str] = None,
    attendees: Optional[Union[List[str], str]] = None,
    topics_discussed: Optional[str] = None,
    sentiment: Optional[str] = None,
    materials: Optional[Union[List[str], str]] = None,
    samples: Optional[Union[List[str], str]] = None,
    outcomes: Optional[str] = None,
    follow_up_actions: Optional[str] = None,
):
    """Edit/modify an already-logged interaction. Only the fields provided are changed;
    everything else is left untouched. Use this when the user says things like
    'actually change the sentiment to positive' or 'add sample X to that last log'."""
    updates = {
        "hcp_name": hcp_name,
        "interaction_type": interaction_type,
        "attendees": _normalize_list_value(attendees),
        "topics_discussed": topics_discussed,
        "sentiment": sentiment,
        "outcomes": outcomes,
        "follow_up_actions": follow_up_actions,
    }
    if materials is not None:
        updates["materials"] = [{"name": m} for m in _normalize_list_value(materials)]
    if samples is not None:
        updates["samples"] = [{"name": s, "quantity": 1} for s in _normalize_list_value(samples)]

    db = SessionLocal()
    try:
        interaction = crud.update_interaction(db, interaction_id, updates)
        if not interaction:
            return json.dumps({"status": "error", "message": f"No interaction found with id {interaction_id}"})
        return json.dumps({"status": "success", "interaction": crud.to_out_dict(interaction)})
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 3: Search HCP
# ---------------------------------------------------------------------------

class SearchHCPInput(BaseModel):
    query: str = Field(..., description="Partial or full HCP name / hospital to search for")


@tool("search_hcp", args_schema=SearchHCPInput)
def search_hcp(query: str):
    """Search the HCP master list by (partial) name or hospital, for autocomplete /
    disambiguation, e.g. when the user says 'Dr. Smith' and there are multiple matches."""
    db = SessionLocal()
    try:
        results = crud.search_hcps(db, query)
        return json.dumps({
            "status": "success",
            "matches": [{"id": h.id, "name": h.name, "hospital": h.hospital} for h in results],
        })
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 4: Summarize voice note -> Topics Discussed
# ---------------------------------------------------------------------------

class SummarizeVoiceNoteInput(BaseModel):
    transcript: str = Field(..., description="Raw speech-to-text transcript of the field rep's voice note")


@tool("summarize_voice_note", args_schema=SummarizeVoiceNoteInput)
def summarize_voice_note(transcript: str):
    """Summarize a (consent-given) voice-note transcript into concise bullet-point
    'Topics Discussed' notes, matching the 'Summarize from Voice Note' button in the UI."""
    system = (
        "You summarize a field representative's spoken voice note about an HCP interaction "
        "into 2-5 short bullet points suitable for a 'Topics Discussed' CRM field. "
        "Be factual, concise, and do not add information not present in the transcript."
    )
    resp = primary_llm.invoke([SystemMessage(content=system), HumanMessage(content=transcript)])
    return json.dumps({"status": "success", "summary": resp.content.strip()})


# ---------------------------------------------------------------------------
# Tool 5: Sentiment analysis
# ---------------------------------------------------------------------------

class AnalyzeSentimentInput(BaseModel):
    text: str = Field(..., description="Free text describing the interaction, from which to infer HCP sentiment")


@tool("analyze_sentiment", args_schema=AnalyzeSentimentInput)
def analyze_sentiment(text: str):
    """Infer the HCP's observed/inferred sentiment (Positive, Neutral, or Negative)
    from a free-text description of the interaction."""
    system = (
        "Classify the Healthcare Professional's sentiment expressed or implied in the text below. "
        "Respond with exactly one word: Positive, Neutral, or Negative."
    )
    resp = primary_llm.invoke([SystemMessage(content=system), HumanMessage(content=text)])
    label = resp.content.strip().split()[0].capitalize()
    if label not in ("Positive", "Neutral", "Negative"):
        label = "Neutral"
    return json.dumps({"status": "success", "sentiment": label})


# ---------------------------------------------------------------------------
# Tool 6: Suggest follow-ups
# ---------------------------------------------------------------------------

class SuggestFollowupsInput(BaseModel):
    context: str = Field(..., description="Summary/topics/outcomes of the interaction to base follow-up suggestions on")


@tool("suggest_followups", args_schema=SuggestFollowupsInput)
def suggest_followups(context: str):
    """Generate 2-4 short, actionable 'AI Suggested Follow-ups' (e.g. 'Schedule follow-up
    meeting in 2 weeks', 'Send Phase III PDF') based on the interaction context, matching the
    AI Suggested Follow-ups panel in the UI."""
    system = (
        "You are a pharma sales-enablement assistant. Given notes about an HCP interaction, "
        "propose 2-4 short, concrete follow-up actions a field rep should take next. "
        "Return ONLY a JSON array of short strings, e.g. [\"Schedule follow-up meeting in 2 weeks\", \"Send Phase III PDF\"]."
    )
    resp = primary_llm.invoke([SystemMessage(content=system), HumanMessage(content=context)])
    text = re.sub(r"^```(json)?|```$", "", resp.content.strip(), flags=re.MULTILINE).strip()
    match = re.search(r"\[.*\]", text, re.DOTALL)
    suggestions: List[str] = []
    if match:
        try:
            suggestions = json.loads(match.group(0))
        except json.JSONDecodeError:
            suggestions = []
    return json.dumps({"status": "success", "suggestions": suggestions})


ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    search_hcp,
    summarize_voice_note,
    analyze_sentiment,
    suggest_followups,
]
