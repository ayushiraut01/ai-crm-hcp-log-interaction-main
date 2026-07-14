"""
The LangGraph agent that powers the conversational side of the "Log HCP
Interaction" screen (the right-hand "AI Assistant" chat panel).

ROLE OF THE AGENT
------------------
The agent acts as an AI co-pilot for the field representative. Instead of the
rep manually filling every field of the structured form, they can describe
the interaction in plain language (typed or transcribed from voice), and the
agent:
  1. Understands intent (log a new interaction vs. edit an existing one vs.
     look up an HCP vs. just ask a question).
  2. Calls the right tool(s) - log_interaction / edit_interaction /
     search_hcp / summarize_voice_note / analyze_sentiment /
     suggest_followups - to do the actual work against the CRM database.
  3. Uses the Groq-hosted LLM (gemma2-9b-it, falling back to
     llama-3.3-70b-versatile) both for reasoning about which tool to call
     AND inside tools like log_interaction for entity extraction /
     summarization.
  4. Reports back to the rep in natural language, and returns the structured
     interaction record so the frontend can render/update the form fields on
     the left in real time (keeping the form and chat in sync).

This is implemented as a standard LangGraph "ReAct"-style loop: an `agent`
node calls the tool-bound LLM; if the LLM responds with tool call(s), a
`tools` node executes them and the result is fed back to the `agent` node;
this repeats until the LLM responds with a plain answer (no more tool
calls), at which point the graph ends.
"""
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

from app.agent.state import AgentState
from app.agent.tools import ALL_TOOLS
from app.agent.llm import primary_llm

SYSTEM_PROMPT = """You are the AI Assistant embedded in an AI-first pharmaceutical CRM's
"Log HCP Interaction" screen. You help field representatives log and edit interactions with
Healthcare Professionals (HCPs) via natural conversation instead of (or alongside) the
structured form.

Guidelines:
- When the rep describes an interaction (e.g. "Met Dr. Smith, discussed Product X efficacy,
  positive sentiment, shared brochure"), call the `log_interaction` tool with `raw_text` set to
  their message so the details are extracted and saved automatically.
- When the rep asks to change something about an interaction they already logged, call
  `edit_interaction` with the interaction_id from the previous tool result and only the fields
  that changed.
- Use `search_hcp` if the HCP name is ambiguous or you need to confirm who they mean.
- Use `summarize_voice_note` if the rep pastes/dictates a longer raw transcript.
- Use `analyze_sentiment` if sentiment isn't explicit and you need to infer it.
- After successfully logging an interaction, call `suggest_followups` with the interaction's
  topics/outcomes to propose next steps, then mention them briefly in your reply.
- Keep replies short, professional, and life-sciences-appropriate. Never invent clinical facts.
"""

llm_with_tools = primary_llm.bind_tools(ALL_TOOLS)


def agent_node(state: AgentState):
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(ALL_TOOLS))

    graph.add_edge(START, "agent")
    # tools_condition inspects the last AIMessage: routes to "tools" if it has
    # tool_calls, otherwise routes to END.
    graph.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    # MemorySaver gives each chat `session_id` (used as LangGraph `thread_id`)
    # its own persisted conversation state, so the agent remembers the
    # interaction_id it just logged when the rep says "actually change ...".
    checkpointer = MemorySaver()
    return graph.compile(checkpointer=checkpointer)


agent_graph = build_graph()
