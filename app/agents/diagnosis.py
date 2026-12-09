import json

from app.disagreement import detect_disagreement, same_condition
from app.llm import call_llm_structured
from app.rag.retriever import retrieve
from app.schemas import AlternativeDiagnosis, Diagnosis
from app.state import GraphState

SYSTEM_PROMPT = (
    "You are the diagnosis reasoning agent in a multi-agent medical decision-support system. You "
    "receive independent findings from cardiology, radiology, pathology, neurology, and general "
    "physician agents, plus supporting clinical guideline excerpts. Synthesize and weigh these "
    "opinions (do not simply pick the single highest-confidence finding) to produce one final "
    "diagnosis with an overall confidence score (0-100) and reasoning that references which "
    "specialist findings and guideline evidence support the conclusion. List which specialists "
    "contributed meaningfully to the diagnosis."
)


def _ensure_alternative(diagnosis: Diagnosis, condition: str, confidence: float, why: str) -> None:
    if same_condition(diagnosis.condition, condition):
        return
    if any(same_condition(item.condition, condition) for item in diagnosis.alternatives):
        return
    diagnosis.alternatives.insert(
        0,
        AlternativeDiagnosis(condition=condition, confidence=confidence, why_not_primary=why),
    )


def _apply_disagreement(diagnosis: Diagnosis, disagreement: dict) -> Diagnosis:
    """Keep the two named conditions separate when the model blends them."""
    diagnosis.provisional = True
    left = disagreement["left_condition"]
    right = disagreement["right_condition"]
    matches_either = same_condition(diagnosis.condition, left) or same_condition(diagnosis.condition, right)
    if not matches_either:
        diagnosis.condition = left
        diagnosis.reasoning = (
            f"Provisional, because cardiology and general medicine disagreed. "
            f"Primary follows cardiology ({left}) rather than a blended label. {diagnosis.reasoning}"
        )
    _ensure_alternative(
        diagnosis,
        right,
        disagreement.get("right_confidence") or 0,
        "General medicine named this separately from cardiology. The two conditions were not combined.",
    )
    _ensure_alternative(
        diagnosis,
        left,
        disagreement.get("left_confidence") or 0,
        "Cardiology named this, and it was not merged with the general-medicine finding.",
    )
    return diagnosis


def diagnosis_node(state: GraphState) -> dict:
    findings = state["specialist_findings"]
    disagreement = detect_disagreement(findings)
    top_finding = max(findings, key=lambda f: f["confidence"])
    evidence = retrieve(top_finding["finding"])

    conflict = ""
    if disagreement:
        conflict = (
            "\n\nCardiology and general medicine named different conditions: "
            f"cardiology said \"{disagreement['left_condition']}\"; "
            f"general medicine said \"{disagreement['right_condition']}\". "
            "Do not average these into a blended condition name. Set provisional to true. "
            "Choose one as the primary only when the findings support it, and put the other in alternatives."
        )

    user_prompt = (
        f"Specialist findings:\n{json.dumps(findings, indent=2)}\n\n"
        f"Additional guideline evidence:\n" + "\n".join(f"- {e}" for e in evidence) + conflict
    )

    diagnosis = call_llm_structured(SYSTEM_PROMPT, user_prompt, Diagnosis)
    if disagreement:
        diagnosis = _apply_disagreement(diagnosis, disagreement)
    return {"diagnosis": diagnosis.model_dump(), "disagreement": disagreement}
