import json
from typing import Callable

from app.llm import call_llm_structured
from app.rag.retriever import retrieve
from app.schemas import SpecialistFinding
from app.state import GraphState


def run_specialist(
    name: str,
    system_prompt: str,
    build_query_fn: Callable[[dict], str],
    state: GraphState,
    image_data_url: str | None = None,
) -> dict:
    case = state["normalized_case"]
    query = build_query_fn(case)
    evidence = retrieve(query) if query.strip() else []

    user_prompt = (
        f"Patient case data:\n{json.dumps(case, indent=2)}\n\n"
        f"Relevant guideline excerpts:\n" + "\n".join(f"- {e}" for e in evidence)
    )

    finding = call_llm_structured(system_prompt, user_prompt, SpecialistFinding, image_data_url=image_data_url)
    finding.specialist = name
    finding.supporting_evidence = evidence
    return {"specialist_findings": [finding.model_dump()]}
