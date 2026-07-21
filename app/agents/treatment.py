import json

from app.llm import call_llm_structured
from app.rag.retriever import retrieve
from app.schemas import Treatment
from app.state import GraphState

SYSTEM_PROMPT = (
    "You are the treatment recommendation agent in a multi-agent medical decision-support system. "
    "Given a diagnosis and supporting clinical guideline excerpts, recommend an ordered list of "
    "evidence-based next steps (e.g. medications, procedures, monitoring). Reference which "
    "guidelines informed each recommendation. This output is for clinician review, not autonomous "
    "action — do not include specific drug dosages beyond what the guideline excerpts state."
)


def treatment_node(state: GraphState) -> dict:
    diagnosis = state["diagnosis"]
    evidence = retrieve(diagnosis["condition"])

    user_prompt = (
        f"Diagnosis:\n{json.dumps(diagnosis, indent=2)}\n\n"
        f"Relevant guideline excerpts:\n" + "\n".join(f"- {e}" for e in evidence)
    )

    treatment = call_llm_structured(SYSTEM_PROMPT, user_prompt, Treatment)
    return {"treatment": treatment.model_dump()}
