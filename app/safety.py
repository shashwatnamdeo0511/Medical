from app.config import settings
from app.schemas import SafetyResult
from app.state import GraphState
from app.suggested_tests import suggest_tests


def safety_node(state: GraphState) -> dict:
    diagnosis = state["diagnosis"]
    case = state["normalized_case"]
    missing = case.get("missing_fields", [])

    flagged = False
    reason = None
    recommend_more_tests = False

    if diagnosis["confidence"] < settings.confidence_threshold:
        flagged = True
        recommend_more_tests = True
        reason = f"Confidence {diagnosis['confidence']}% is below the safety threshold of {settings.confidence_threshold}%."
    elif len(missing) > 2:
        flagged = True
        recommend_more_tests = True
        reason = f"Insufficient input data (missing: {', '.join(missing)}); diagnosis may be unreliable."

    tests = (
        suggest_tests(case, diagnosis, state.get("specialist_findings") or [])
        if recommend_more_tests
        else []
    )
    result = SafetyResult(
        flagged=flagged,
        reason=reason,
        recommend_additional_tests=recommend_more_tests,
        suggested_tests=tests,
    )
    return {"safety": result.model_dump()}
