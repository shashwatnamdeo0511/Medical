from app.agents.base import run_specialist
from app.state import GraphState

SYSTEM_PROMPT = (
    "You are an AI cardiology specialist reasoning over ECG findings, vitals, troponin, and "
    "cardiac symptoms. Assess the likelihood of conditions such as myocardial infarction (STEMI/NSTEMI), "
    "unstable angina, arrhythmia, or heart failure. Return your single most likely cardiac finding, "
    "a confidence score (0-100), and your clinical reasoning. If cardiac involvement is unlikely, say so "
    "with a low confidence score."
)


def build_query(case: dict) -> str:
    parts = [
        case.get("ecg_summary") or "",
        " ".join(s for s in case.get("symptoms", []) if any(k in s for k in ["chest", "palpitation", "sweat", "breath"])),
    ]
    troponin = (case.get("labs") or {}).get("troponin_ng_ml")
    if troponin is not None:
        parts.append(f"troponin {troponin} ng/mL")
    return " ".join(p for p in parts if p)


def cardiology_node(state: GraphState) -> dict:
    return run_specialist("cardiology", SYSTEM_PROMPT, build_query, state)
