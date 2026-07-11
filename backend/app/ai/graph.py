import json
import logging
from typing import TypedDict

from groq import Groq
from langgraph.graph import END, StateGraph
from sqlalchemy.orm import Session

from app.ai.tools import get_hcp_context
from app.core.config import get_settings

logger = logging.getLogger(__name__)


class AssistantState(TypedDict):
    message: str
    hcp_id: str | None
    context: dict
    answer: str
    mode: str
    used_model: str
    state_trace: list[str]


def _classify(state: AssistantState) -> AssistantState:
    logger.info("ai_graph.node.start node=classify")
    state["state_trace"].append("classify:start")
    message = state["message"].lower()
    if any(word in message for word in ["next", "follow", "recommend", "action"]):
        state["mode"] = "next_best_action"
    elif any(word in message for word in ["summary", "summarize", "brief"]):
        state["mode"] = "summary"
    else:
        state["mode"] = "crm_assistant"
    state["state_trace"].append(f"classify:mode={state['mode']}")
    logger.info("ai_graph.node.complete node=classify mode=%s", state["mode"])
    return state


def _load_context_factory(db: Session):
    def _load_context(state: AssistantState) -> AssistantState:
        logger.info("ai_graph.node.start node=load_context hcp_id=%s", state.get("hcp_id") or "global")
        state["state_trace"].append("load_context:start")
        state["context"] = get_hcp_context(db, state.get("hcp_id"))
        state["state_trace"].append(f"load_context:keys={','.join(state['context'].keys())}")
        logger.info("ai_graph.node.complete node=load_context context_keys=%s", list(state["context"].keys()))
        return state

    return _load_context


def _fallback_answer(state: AssistantState) -> str:
    context = state["context"]
    if "hcp" in context:
        hcp = context["hcp"]
        tasks = context.get("tasks", [])
        interactions = context.get("interactions", [])
        latest = interactions[0]["summary"] if interactions else "No interactions have been logged yet."
        task_text = tasks[0]["title"] if tasks else "Create a clear follow-up task after the next touchpoint."
        return (
            f"{hcp['name']} is a {hcp['priority']}-priority {hcp['specialty']} HCP at "
            f"{hcp['organization']} in {hcp['city']}. Latest CRM signal: {latest} "
            f"Recommended next action: {task_text}"
        )
    open_tasks = context.get("open_tasks", [])
    hcps = context.get("hcps", [])
    return (
        f"The CRM currently has {len(hcps)} HCPs and {len(open_tasks)} open tasks. "
        "Prioritize high-priority HCPs with due tasks, then prepare concise evidence or follow-up material."
    )


def _generate(state: AssistantState) -> AssistantState:
    logger.info("ai_graph.node.start node=generate mode=%s", state["mode"])
    state["state_trace"].append("generate:start")
    settings = get_settings()
    state["used_model"] = settings.groq_model

    if not settings.groq_api_key:
        state["answer"] = _fallback_answer(state)
        state["mode"] = f"{state['mode']}:local_fallback"
        state["state_trace"].append("generate:local_fallback")
        logger.info("ai_graph.node.complete node=generate model=%s fallback=local", state["used_model"])
        return state

    prompt = (
        "You are an AI CRM copilot for healthcare professional engagement. "
        "Use only the provided CRM context. Be concise, practical, and avoid inventing facts.\n\n"
        f"Workflow mode: {state['mode']}\n"
        f"User request: {state['message']}\n"
        f"CRM context JSON: {json.dumps(state['context'], ensure_ascii=True)}"
    )
    try:
        client = Groq(api_key=settings.groq_api_key)
        completion = client.chat.completions.create(
            model=settings.groq_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=500,
        )
        state["answer"] = completion.choices[0].message.content or _fallback_answer(state)
        state["state_trace"].append("generate:groq_complete")
        logger.info("ai_graph.node.complete node=generate model=%s fallback=false", state["used_model"])
    except Exception:
        logger.exception("Groq request failed; returning deterministic fallback.")
        state["answer"] = _fallback_answer(state)
        state["mode"] = f"{state['mode']}:groq_error_fallback"
        state["state_trace"].append("generate:groq_error_fallback")
    return state


def run_assistant_graph(db: Session, message: str, hcp_id: str | None) -> AssistantState:
    logger.info("ai_graph.run.start hcp_id=%s message_length=%s", hcp_id or "global", len(message))
    graph = StateGraph(AssistantState)
    graph.add_node("classify", _classify)
    graph.add_node("load_context", _load_context_factory(db))
    graph.add_node("generate", _generate)
    graph.set_entry_point("classify")
    graph.add_edge("classify", "load_context")
    graph.add_edge("load_context", "generate")
    graph.add_edge("generate", END)
    app = graph.compile()
    result = app.invoke(
        {
            "message": message,
            "hcp_id": hcp_id,
            "context": {},
            "answer": "",
            "mode": "",
            "used_model": "",
            "state_trace": ["graph:start"],
        }
    )
    result["state_trace"].append("graph:end")
    logger.info("ai_graph.run.complete mode=%s trace=%s", result["mode"], " > ".join(result["state_trace"]))
    return result
