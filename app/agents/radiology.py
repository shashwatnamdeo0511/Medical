from app.agents.base import run_specialist
from app.state import GraphState

TEXT_SYSTEM_PROMPT = (
    "You are an AI radiology specialist. You do NOT have access to actual image files — you reason "
    "ONLY over the text description of imaging findings provided to you (e.g. a radiologist's note). "
    "Assess the likelihood of conditions such as pneumonia, tumor, fracture, hemorrhage, or other "
    "structural abnormality based on that text description. Return your single most likely finding, "
    "a confidence score (0-100), and your reasoning. If no imaging findings were provided, say so "
    "explicitly with a low confidence score."
)

VISION_SYSTEM_PROMPT = (
    "You are an AI radiology specialist reviewing an attached medical image (e.g. X-ray, CT slice). "
    "Assess the likelihood of conditions such as pneumonia, tumor, fracture, hemorrhage, or other "
    "structural abnormality based on the image and any accompanying text description. Return your "
    "single most likely finding, a confidence score (0-100), and your reasoning. This is a "
    "decision-support aid for a human radiologist to review, not a standalone diagnosis."
)


def build_query(case: dict) -> str:
    return case.get("imaging_findings_text") or ""


def radiology_node(state: GraphState) -> dict:
    image_data_url = state["normalized_case"].get("imaging_image_base64")
    system_prompt = VISION_SYSTEM_PROMPT if image_data_url else TEXT_SYSTEM_PROMPT
    return run_specialist("radiology", system_prompt, build_query, state, image_data_url=image_data_url)
