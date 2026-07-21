from typing import Dict, List, Optional

from app.schemas import CaseResult, DoctorDecisionRequest

_cases: Dict[str, CaseResult] = {}


def save_case(result: CaseResult) -> None:
    _cases[result.case_id] = result


def get_case(case_id: str) -> Optional[CaseResult]:
    return _cases.get(case_id)


def list_cases() -> List[CaseResult]:
    return list(reversed(_cases.values()))


def update_decision(case_id: str, decision: DoctorDecisionRequest) -> Optional[CaseResult]:
    case = _cases.get(case_id)
    if case is None:
        return None
    case.doctor_decision = decision.decision
    case.doctor_notes = decision.notes
    if decision.edited_diagnosis is not None:
        case.diagnosis = decision.edited_diagnosis
    return case
