from langgraph.graph import END, StateGraph

from app.agents.cardiology import cardiology_node
from app.agents.diagnosis import diagnosis_node
from app.agents.general import general_node
from app.agents.interaction_check import interaction_check_node
from app.agents.neurology import neurology_node
from app.agents.pathology import pathology_node
from app.agents.radiology import radiology_node
from app.agents.treatment import treatment_node
from app.preprocessing import preprocess_node
from app.safety import safety_node
from app.state import GraphState

SPECIALISTS = ["cardiology", "radiology", "pathology", "neurology", "general"]


def build_graph():
    g = StateGraph(GraphState)
    g.add_node("preprocess", preprocess_node)
    g.add_node("cardiology", cardiology_node)
    g.add_node("radiology", radiology_node)
    g.add_node("pathology", pathology_node)
    g.add_node("neurology", neurology_node)
    g.add_node("general", general_node)
    g.add_node("diagnosis", diagnosis_node)
    g.add_node("treatment", treatment_node)
    g.add_node("interaction_check", interaction_check_node)
    g.add_node("safety", safety_node)

    g.set_entry_point("preprocess")
    for specialist in SPECIALISTS:
        g.add_edge("preprocess", specialist)
    for specialist in SPECIALISTS:
        g.add_edge(specialist, "diagnosis")
    g.add_edge("diagnosis", "treatment")
    g.add_edge("treatment", "interaction_check")
    g.add_edge("interaction_check", "safety")
    g.add_edge("safety", END)

    return g.compile()


compiled_graph = build_graph()
