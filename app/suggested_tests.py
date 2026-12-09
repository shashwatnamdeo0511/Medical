from app.schemas import SuggestedTest

_MAX_TESTS = 6


def _text(value) -> str:
    return (value or "").lower()


def _symptoms(case: dict) -> str:
    return " ".join(case.get("symptoms") or []).lower()


def _has_any(text: str, words: tuple[str, ...]) -> bool:
    return any(word in text for word in words)


def suggest_tests(case: dict, diagnosis: dict, findings: list[dict]) -> list[dict]:
    """Specific labs, imaging, and bedside checks for a case the safety layer wants worked up further."""
    symptoms = _symptoms(case)
    labs = case.get("labs") or {}
    vitals = case.get("vitals") or {}
    condition = _text(diagnosis.get("condition"))
    finding_text = " ".join(_text(item.get("finding")) for item in findings)
    clinical = f"{symptoms} {condition} {finding_text}"
    has_imaging = bool(case.get("imaging_findings_text") or case.get("imaging_image_base64"))
    tests: list[SuggestedTest] = []
    seen: set[str] = set()

    def add(name: str, kind: str, reason: str) -> None:
        key = name.lower()
        if key in seen or len(tests) >= _MAX_TESTS:
            return
        seen.add(key)
        tests.append(SuggestedTest(name=name, kind=kind, reason=reason))

    if not any(value is not None and value != "" for value in vitals.values()):
        add(
            "Full vital signs",
            "bedside",
            "Heart rate, blood pressure, oxygen saturation, and temperature were not recorded.",
        )

    if not case.get("ecg_summary") and _has_any(clinical, ("chest", "palpitation", "syncope", "stemi", "coronary", "angina")):
        add("12-lead ECG", "bedside", "Cardiac symptoms are present and no ECG summary was provided.")

    if labs.get("troponin_ng_ml") is None and _has_any(clinical, ("chest", "sweat", "stemi", "coronary", "angina", "myocardial")):
        add("Troponin", "lab", "Chest or coronary symptoms are present and troponin was not resulted.")

    if labs.get("d_dimer_ng_ml") is None and _has_any(clinical, ("breath", "hemoptysis", "pulmonary embolism", "pleuritic")):
        add(
            "D-dimer",
            "lab",
            "Shortness of breath or a possible pulmonary embolism is in view, and D-dimer was not resulted.",
        )

    if labs.get("wbc_count") is None and _has_any(clinical, ("fever", "cough", "pneumonia")):
        add("CBC with white cell count", "lab", "Infectious symptoms are present and the white cell count was not resulted.")

    if labs.get("crp_mg_l") is None and _has_any(clinical, ("fever", "cough", "pneumonia")):
        add("CRP", "lab", "Infectious symptoms are present and CRP was not resulted.")

    if labs.get("hemoglobin_g_dl") is None and _has_any(clinical, ("anemia", "bleed", "fatigue", "pallor")):
        add("CBC with hemoglobin", "lab", "Bleeding or anemia symptoms are present and hemoglobin was not resulted.")

    if labs.get("glucose_mg_dl") is None and _has_any(
        clinical, ("slurred", "seizure", "facial droop", "weakness", "confusion", "stroke")
    ):
        add("Fingerstick glucose", "bedside", "Neurologic symptoms are present and glucose was not resulted.")

    if not has_imaging and _has_any(clinical, ("breath", "cough", "chest", "hemoptysis", "pneumonia")):
        add("Chest X-ray", "imaging", "Chest or respiratory symptoms are present and no imaging was provided.")

    if not has_imaging and _has_any(clinical, ("slurred", "facial droop", "seizure", "weakness", "stroke", "headache")):
        add("Non-contrast CT head", "imaging", "Neurologic symptoms are present and no brain imaging was provided.")

    imaging = _text(case.get("imaging_findings_text"))
    pe_in_view = "pulmonary embolism" in clinical or " pe " in f" {clinical} "
    already_has_ctpa = "pulmonary angi" in imaging or "ctpa" in imaging
    if pe_in_view and not already_has_ctpa:
        add(
            "CT pulmonary angiography",
            "imaging",
            "Pulmonary embolism is in the differential and no CT pulmonary angiogram was described.",
        )

    if not tests:
        add(
            "Repeat the study most likely to change the leading diagnosis",
            "lab",
            "Confidence is low and the recorded labs and imaging do not identify a single missing result.",
        )

    return [item.model_dump() for item in tests]
