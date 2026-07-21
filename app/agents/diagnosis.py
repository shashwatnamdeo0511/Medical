import json

from app.llm import call_llm_structured
from app.rag.retriever import retrieve
from app.schemas import Diagnosis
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


def diagnosis_node(state: GraphState) -> dict:
    findings = state["specialist_findings"]
    top_finding = max(findings, key=lambda f: f["confidence"])
    evidence = retrieve(top_finding["finding"])

    user_prompt = (
        f"Specialist findings:\n{json.dumps(findings, indent=2)}\n\n"
        f"Additional guideline evidence:\n" + "\n".join(f"- {e}" for e in evidence)
    )

    diagnosis = call_llm_structured(SYSTEM_PROMPT, user_prompt, Diagnosis)
    return {"diagnosis": diagnosis.model_dump()}
