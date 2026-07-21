from app.agents.base import run_specialist
from app.state import GraphState

SYSTEM_PROMPT = (
    "You are an AI radiology specialist. You do NOT have access to actual image files — you reason "
    "ONLY over the text description of imaging findings provided to you (e.g. a radiologist's note). "
    "Assess the likelihood of conditions such as pneumonia, tumor, fracture, hemorrhage, or other "
    "structural abnormality based on that text description. Return your single most likely finding, "
    "a confidence score (0-100), and your reasoning. If no imaging findings were provided, say so "
    "explicitly with a low confidence score."
)


def build_query(case: dict) -> str:
    return case.get("imaging_findings_text") or ""


def radiology_node(state: GraphState) -> dict:
    return run_specialist("radiology", SYSTEM_PROMPT, build_query, state)
