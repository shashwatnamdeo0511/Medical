import json
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from app.config import settings
from app.follow_up import answer_follow_up
from app.graph import compiled_graph
from app.rag.retriever import get_retriever
from app.schemas import CaseResult, CaseSummary, DoctorDecisionRequest, FollowUpRequest, PatientCase
from app.store import append_follow_up, get_case, list_cases, save_case, update_decision

app = FastAPI(title="Multi-Agent Medical Diagnosis MVP")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    get_retriever()
    get_retriever(settings.interactions_kb_dir)


def _build_case_result(case_id: str, patient_case: PatientCase, final_state: dict) -> CaseResult:
    return CaseResult(
        case_id=case_id,
        patient_case=patient_case,
        specialist_findings=final_state["specialist_findings"],
        diagnosis=final_state["diagnosis"],
        treatment=final_state["treatment"],
        safety=final_state["safety"],
        interaction_check=final_state.get("interaction_check", {"flagged": False}),
        disagreement=final_state.get("disagreement"),
    )


@app.post("/cases", response_model=CaseResult)
def submit_case(patient_case: PatientCase) -> CaseResult:
    case_id = str(uuid4())
    initial_state = {"case_id": case_id, "raw_case": patient_case.model_dump()}
    final_state = compiled_graph.invoke(initial_state)

    result = _build_case_result(case_id, patient_case, final_state)
    save_case(result)
    return result


@app.post("/cases/stream")
def submit_case_stream(patient_case: PatientCase) -> StreamingResponse:
    def event_stream():
        case_id = str(uuid4())
        initial_state = {"case_id": case_id, "raw_case": patient_case.model_dump()}
        accumulated: dict = {"specialist_findings": []}

        try:
            for update in compiled_graph.stream(initial_state, stream_mode="updates"):
                for node_name, node_output in update.items():
                    for key, value in node_output.items():
                        if key == "specialist_findings":
                            accumulated["specialist_findings"].extend(value)
                        else:
                            accumulated[key] = value
                    yield f"event: node\ndata: {json.dumps({'node': node_name, 'output': node_output})}\n\n"
        except Exception as exc:
            yield f"event: error\ndata: {json.dumps({'message': str(exc)})}\n\n"
            return

        result = _build_case_result(case_id, patient_case, accumulated)
        save_case(result)
        yield f"event: done\ndata: {result.model_dump_json()}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.get("/cases", response_model=list[CaseSummary])
def list_all_cases() -> list[CaseSummary]:
    return [
        CaseSummary(
            case_id=c.case_id,
            condition=c.diagnosis.condition,
            confidence=c.diagnosis.confidence,
            flagged=c.safety.flagged,
            doctor_decision=c.doctor_decision,
            created_at=c.created_at,
        )
        for c in list_cases()
    ]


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


@app.post("/cases/{case_id}/ask", response_model=CaseResult)
def ask_about_case(case_id: str, body: FollowUpRequest) -> CaseResult:
    case = get_case(case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    exchange = answer_follow_up(case, body.question)
    updated = append_follow_up(case_id, exchange)
    if updated is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return updated
