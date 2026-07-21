from app.config import settings
from app.schemas import SafetyResult
from app.state import GraphState


def safety_node(state: GraphState) -> dict:
    diagnosis = state["diagnosis"]
    missing = state["normalized_case"].get("missing_fields", [])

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

    result = SafetyResult(flagged=flagged, reason=reason, recommend_additional_tests=recommend_more_tests)
    return {"safety": result.model_dump()}
