import re

# Phrases that refer to the same condition. Matching is on word boundaries so "pe" does not hit "pneumonia".
_RELATED = (
    ("stemi", "nstemi", "myocardial infarction", "acute coronary", "acs", "unstable angina", "heart attack"),
    ("pneumonia", "community acquired pneumonia", "consolidation"),
    ("stroke", "cva", "tia", "cerebrovascular"),
    ("pulmonary embolism", "pe"),
    ("anemia", "anaemia"),
    ("heart failure", "chf", "congestive heart failure"),
)

_NEGATIVE = ("unlikely", "no acute", "no significant", "unremarkable", "nothing notable", "not suggestive")


def _canon(text: str) -> str:
    cleaned = re.sub(r"[^a-z0-9\s]", " ", (text or "").lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def _mentions(text: str, phrase: str) -> bool:
    canon = _canon(text)
    phrase = _canon(phrase)
    if not phrase:
        return False
    if " " in phrase:
        return phrase in canon
    return phrase in canon.split()


def same_condition(left: str, right: str) -> bool:
    canon_left = _canon(left)
    canon_right = _canon(right)
    if not canon_left or not canon_right:
        return True
    if canon_left == canon_right or canon_left in canon_right or canon_right in canon_left:
        return True
    for group in _RELATED:
        if any(_mentions(left, phrase) for phrase in group) and any(_mentions(right, phrase) for phrase in group):
            return True
    if any(phrase in canon_left for phrase in _NEGATIVE) and any(phrase in canon_right for phrase in _NEGATIVE):
        return True
    return False


def detect_disagreement(findings: list[dict]) -> dict | None:
    by_name = {item.get("specialist"): item for item in findings}
    cardiology = by_name.get("cardiology")
    general = by_name.get("general")
    if not cardiology or not general:
        return None
    left = cardiology.get("finding") or ""
    right = general.get("finding") or ""
    if same_condition(left, right):
        return None
    return {
        "left_specialist": "cardiology",
        "left_condition": left,
        "left_confidence": cardiology.get("confidence") or 0,
        "right_specialist": "general",
        "right_condition": right,
        "right_confidence": general.get("confidence") or 0,
        "summary": (
            f"Cardiology named {left}. General medicine named {right}. "
            "These were not averaged into one diagnosis."
        ),
    }
