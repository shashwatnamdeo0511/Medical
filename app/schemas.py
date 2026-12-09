from datetime import datetime
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class Vitals(BaseModel):
    heart_rate: Optional[int] = None
    bp_systolic: Optional[int] = None
    bp_diastolic: Optional[int] = None
    spo2: Optional[int] = None
    temperature_c: Optional[float] = None


class LabValues(BaseModel):
    troponin_ng_ml: Optional[float] = None
    glucose_mg_dl: Optional[float] = None
    hemoglobin_g_dl: Optional[float] = None
    wbc_count: Optional[float] = None
    crp_mg_l: Optional[float] = None
    d_dimer_ng_ml: Optional[float] = None
    other: Dict[str, float] = Field(default_factory=dict)


class Medication(BaseModel):
    name: str
    dose: Optional[str] = None
    frequency: Optional[str] = None


class Allergy(BaseModel):
    substance: str
    reaction: Optional[str] = None
    severity: Optional[str] = None


class Comorbidity(BaseModel):
    name: str
    status: Optional[str] = None


class ImagingObservation(BaseModel):
    modality: str
    body_region: str
    finding: str
    severity: Optional[str] = None


class PatientCase(BaseModel):
    age: int
    sex: str
    symptoms: List[str]
    vitals: Vitals = Field(default_factory=Vitals)
    labs: LabValues = Field(default_factory=LabValues)
    ecg_summary: Optional[str] = None
    imaging_findings_text: Optional[str] = None
    imaging_image_base64: Optional[str] = None
    imaging_observations: List[ImagingObservation] = Field(default_factory=list)
    history: Optional[str] = None
    medications: List[Medication] = Field(default_factory=list)
    allergies: List[Allergy] = Field(default_factory=list)
    comorbidities: List[Comorbidity] = Field(default_factory=list)
    report_metadata: Dict[str, str] = Field(default_factory=dict)


class SpecialistFinding(BaseModel):
    specialist: str = ""
    finding: str
    confidence: float
    reasoning: str
    supporting_evidence: List[str] = Field(default_factory=list)


class AlternativeDiagnosis(BaseModel):
    condition: str
    confidence: float
    why_not_primary: str


class EvidenceAttribution(BaseModel):
    claim: str
    evidence: str
    source: str


class Diagnosis(BaseModel):
    condition: str
    confidence: float
    reasoning: str
    contributing_specialists: List[str] = Field(default_factory=list)
    alternatives: List[AlternativeDiagnosis] = Field(default_factory=list)
    evidence_attribution: List[EvidenceAttribution] = Field(default_factory=list)
    provisional: bool = False


class Treatment(BaseModel):
    steps: List[str]
    referenced_guidelines: List[str] = Field(default_factory=list)
    cautions: List[str] = Field(default_factory=list)


class SuggestedTest(BaseModel):
    name: str
    kind: Literal["lab", "imaging", "bedside"]
    reason: str


class SafetyResult(BaseModel):
    flagged: bool
    reason: Optional[str] = None
    recommend_additional_tests: bool = False
    suggested_tests: List[SuggestedTest] = Field(default_factory=list)
    checks: List[str] = Field(default_factory=list)
    blocked_recommendations: List[str] = Field(default_factory=list)
    evidence_coverage_ratio: float = 0.0


class SpecialistDisagreement(BaseModel):
    left_specialist: str
    left_condition: str
    left_confidence: float = 0
    right_specialist: str
    right_condition: str
    right_confidence: float = 0
    summary: str


class FollowUpExchange(BaseModel):
    question: str
    answer: str
    supporting_evidence: List[str] = Field(default_factory=list)


class InteractionCheckResult(BaseModel):
    flagged: bool
    warnings: List[str] = Field(default_factory=list)


class CaseResult(BaseModel):
    case_id: str
    patient_case: PatientCase
    specialist_findings: List[SpecialistFinding]
    diagnosis: Diagnosis
    treatment: Treatment
    safety: SafetyResult
    interaction_check: InteractionCheckResult = Field(
        default_factory=lambda: InteractionCheckResult(flagged=False)
    )
    disagreement: Optional[SpecialistDisagreement] = None
    follow_ups: List[FollowUpExchange] = Field(default_factory=list)
    knowledge_evidence: Dict[str, List[str]] = Field(default_factory=dict)
    collaboration_summary: Optional[str] = None
    doctor_decision: Optional[str] = None
    doctor_notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class CaseSummary(BaseModel):
    case_id: str
    condition: str
    confidence: float
    flagged: bool
    doctor_decision: Optional[str] = None
    created_at: datetime


class DoctorDecisionRequest(BaseModel):
    decision: Literal["approved", "edited", "rejected"]
    notes: Optional[str] = None
    edited_diagnosis: Optional[Diagnosis] = None


class FollowUpRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
