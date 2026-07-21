from app.agents.base import run_specialist
from app.state import GraphState

SYSTEM_PROMPT = (
    "You are an AI neurology specialist reasoning over neurological symptoms and patient history. "
    "Assess the likelihood of conditions such as stroke, seizure/epilepsy, or Parkinson's disease. "
    "Return your single most likely finding, a confidence score (0-100), and your reasoning. If "
    "there are no neurological symptoms present, say so explicitly with a low confidence score."
)

NEURO_KEYWORDS = ["weak", "droop", "speech", "slurred", "seizure", "tremor", "confusion", "numb", "dizz"]


def build_query(case: dict) -> str:
    neuro_symptoms = [s for s in case.get("symptoms", []) if any(k in s for k in NEURO_KEYWORDS)]
    parts = neuro_symptoms + ([case["history"]] if case.get("history") else [])
    return " ".join(parts)


def neurology_node(state: GraphState) -> dict:
    return run_specialist("neurology", SYSTEM_PROMPT, build_query, state)
