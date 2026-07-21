import json

from app.config import settings
from app.llm import call_llm_structured
from app.rag.retriever import retrieve
from app.schemas import InteractionCheckResult
from app.state import GraphState

SYSTEM_PROMPT = (
    "You are a medication safety agent in a clinical decision-support system. Given a patient's "
    "current medications, documented allergies, and a proposed treatment plan, check for known drug "
    "interactions or contraindications using the reference excerpts provided. Only flag concerns that "
    "are actually supported by the patient data and reference excerpts — do not speculate. If nothing "
    "of concern is found, return flagged=false with an empty warnings list."
)


def interaction_check_node(state: GraphState) -> dict:
    case = state["normalized_case"]
    medications = case.get("medications") or []
    allergies = case.get("allergies") or []
    treatment = state["treatment"]

    if not medications and not allergies:
        return {"interaction_check": InteractionCheckResult(flagged=False).model_dump()}

    query_terms = [m.get("name", "") for m in medications] + [a.get("substance", "") for a in allergies]
    evidence = retrieve(" ".join(query_terms), kb_dir=settings.interactions_kb_dir)

    user_prompt = (
        f"Current medications:\n{json.dumps(medications, indent=2)}\n\n"
        f"Documented allergies:\n{json.dumps(allergies, indent=2)}\n\n"
        f"Proposed treatment steps:\n{json.dumps(treatment.get('steps', []), indent=2)}\n\n"
        f"Reference excerpts:\n" + "\n".join(f"- {e}" for e in evidence)
    )

    result = call_llm_structured(SYSTEM_PROMPT, user_prompt, InteractionCheckResult)
    return {"interaction_check": result.model_dump()}
