from app.agents.base import run_specialist
from app.state import GraphState

SYSTEM_PROMPT = (
    "You are an AI pathology specialist reasoning over laboratory values (blood counts, hemoglobin, "
    "WBC count, glucose, and other labs). Assess the likelihood of conditions such as infection, "
    "anemia, inflammation, or metabolic derangement. Return your single most likely finding, a "
    "confidence score (0-100), and your reasoning. If lab values are largely missing, say so "
    "explicitly with a low confidence score."
)


def build_query(case: dict) -> str:
    labs = case.get("labs") or {}
    parts = []
    if labs.get("wbc_count") is not None:
        parts.append(f"WBC {labs['wbc_count']}")
    if labs.get("hemoglobin_g_dl") is not None:
        parts.append(f"hemoglobin {labs['hemoglobin_g_dl']} g/dL")
    if labs.get("glucose_mg_dl") is not None:
        parts.append(f"glucose {labs['glucose_mg_dl']} mg/dL")
    return " ".join(parts)


def pathology_node(state: GraphState) -> dict:
    return run_specialist("pathology", SYSTEM_PROMPT, build_query, state)
