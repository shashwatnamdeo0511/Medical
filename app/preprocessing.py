from app.state import GraphState

MMOL_TO_MGDL = 18.0182

REQUIRED_FIELDS = ["symptoms", "vitals", "labs", "ecg_summary", "imaging_findings_text", "history"]


def preprocess_node(state: GraphState) -> dict:
    case = dict(state["raw_case"])
    labs = dict(case.get("labs") or {})

    if labs.get("glucose_mg_dl") is None and "glucose_mmol_l" in labs.get("other", {}):
        labs["glucose_mg_dl"] = labs["other"]["glucose_mmol_l"] * MMOL_TO_MGDL

    case["labs"] = labs
    case["symptoms"] = [s.strip().lower() for s in case.get("symptoms", []) if s and s.strip()]

    missing_fields = [
        field
        for field in REQUIRED_FIELDS
        if not case.get(field) or (isinstance(case.get(field), dict) and not any(case[field].values()))
    ]
    case["missing_fields"] = missing_fields

    return {"normalized_case": case}
