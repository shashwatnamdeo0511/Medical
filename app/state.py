import operator
from typing import Annotated, List, TypedDict


class GraphState(TypedDict, total=False):
    case_id: str
    raw_case: dict
    normalized_case: dict
    specialist_findings: Annotated[List[dict], operator.add]
    diagnosis: dict
    treatment: dict
    interaction_check: dict
    safety: dict
    disagreement: dict
