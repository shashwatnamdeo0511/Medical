import json

from pydantic import BaseModel

from app.llm import call_llm_structured
from app.rag.retriever import retrieve
from app.schemas import CaseResult, FollowUpExchange


class _FollowUpDraft(BaseModel):
    answer: str


_SYSTEM_PROMPT = (
    "You answer one follow-up question from the doctor reviewing a case that has already been analyzed. "
    "Use only the recorded case, the specialist findings, the diagnosis, and the guideline excerpts. "
    "Do not invent a new full workup and do not average conflicting specialist opinions. "
    "If the excerpts do not address the question, say what the case supports and what the excerpts do not cover. "
    "This is decision support for a physician."
)


def answer_follow_up(case: CaseResult, question: str) -> FollowUpExchange:
    evidence = retrieve(f"{question}\n{case.diagnosis.condition}")
    patient = case.patient_case.model_dump()
    patient.pop("imaging_image_base64", None)
    brief = {
        "patient": patient,
        "specialist_findings": [
            {
                "specialist": item.specialist,
                "finding": item.finding,
                "confidence": item.confidence,
                "reasoning": item.reasoning,
            }
            for item in case.specialist_findings
        ],
        "diagnosis": case.diagnosis.model_dump(),
        "disagreement": case.disagreement.model_dump() if case.disagreement else None,
        "treatment_steps": case.treatment.steps,
        "safety": case.safety.model_dump(),
    }
    user_prompt = (
        f"Doctor's question: {question.strip()}\n\n"
        f"Recorded case:\n{json.dumps(brief, indent=2, default=str)}\n\n"
        "Guideline excerpts:\n" + "\n".join(f"- {item}" for item in evidence)
    )
    draft = call_llm_structured(_SYSTEM_PROMPT, user_prompt, _FollowUpDraft)
    return FollowUpExchange(question=question.strip(), answer=draft.answer, supporting_evidence=evidence)
