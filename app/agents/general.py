from app.agents.base import run_specialist
from app.state import GraphState

SYSTEM_PROMPT = (
    "You are an AI general physician acting as a catch-all specialist. Consider the full patient "
    "picture (symptoms, vitals, history) for anything that may not fit neatly into cardiology, "
    "radiology, pathology, or neurology. Return your single most likely finding, a confidence score "
    "(0-100), and your reasoning. If nothing notable stands out beyond what a specialist would "
    "already cover, say so with a low confidence score."
)


def build_query(case: dict) -> str:
    parts = case.get("symptoms", []) + ([case["history"]] if case.get("history") else [])
    return " ".join(parts)


def general_node(state: GraphState) -> dict:
    return run_specialist("general", SYSTEM_PROMPT, build_query, state)
