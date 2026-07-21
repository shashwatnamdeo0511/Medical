from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.graph import compiled_graph
from app.rag.retriever import get_retriever
from app.schemas import CaseResult, DoctorDecisionRequest, PatientCase
from app.store import get_case, save_case, update_decision

app = FastAPI(title="Multi-Agent Medical Diagnosis MVP")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    get_retriever()


@app.post("/cases", response_model=CaseResult)
def submit_case(patient_case: PatientCase) -> CaseResult:
    case_id = str(uuid4())
    initial_state = {"case_id": case_id, "raw_case": patient_case.model_dump()}
    final_state = compiled_graph.invoke(initial_state)

    result = CaseResult(
        case_id=case_id,
        patient_case=patient_case,
        specialist_findings=final_state["specialist_findings"],
        diagnosis=final_state["diagnosis"],
        treatment=final_state["treatment"],
        safety=final_state["safety"],
    )
    save_case(result)
    return result


@app.get("/cases/{case_id}", response_model=CaseResult)
def read_case(case_id: str) -> CaseResult:
    result = get_case(case_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return result


@app.post("/cases/{case_id}/decision", response_model=CaseResult)
def submit_decision(case_id: str, decision: DoctorDecisionRequest) -> CaseResult:
    result = update_decision(case_id, decision)
    if result is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return result
