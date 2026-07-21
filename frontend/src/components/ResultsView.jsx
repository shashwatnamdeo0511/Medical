import { useState } from "react";
import { CheckIcon, WarningIcon } from "./icons";

function confidenceBand(value) {
  if (value >= 85) return "good";
  if (value >= 70) return "warning";
  return "critical";
}

function Meter({ value }) {
  const band = confidenceBand(value);
  return (
    <div className={`meter ${band}`}>
      <div className="meter-track">
        <div className="meter-fill" style={{ width: `${value}%` }} />
      </div>
      <span className="meter-value">{value.toFixed(0)}%</span>
    </div>
  );
}

function StatusBanner({ kind, children }) {
  const icon =
    kind === "good" ? <CheckIcon /> : kind === "info" ? <span className="pulse-dot" /> : <WarningIcon />;
  return (
    <div className={`status-banner ${kind}`}>
      {icon}
      <span>{children}</span>
    </div>
  );
}

function DiagnosisCard({ diagnosis, onEdit }) {
  const [editing, setEditing] = useState(false);
  const [condition, setCondition] = useState(diagnosis.condition);
  const [reasoning, setReasoning] = useState(diagnosis.reasoning);

  if (editing) {
    return (
      <div className="diagnosis-card">
        <label>
          Condition
          <input value={condition} onChange={(e) => setCondition(e.target.value)} />
        </label>
        <label>
          Reasoning
          <textarea value={reasoning} onChange={(e) => setReasoning(e.target.value)} rows={4} />
        </label>
        <div className="decision-buttons">
          <button
            className="primary"
            onClick={() => {
              onEdit({ ...diagnosis, condition, reasoning });
              setEditing(false);
            }}
          >
            Save edit
          </button>
          <button type="button" onClick={() => setEditing(false)}>
            Cancel
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="diagnosis-card">
      <div className="finding-header">
        <span className="diagnosis-condition">{diagnosis.condition}</span>
        <Meter value={diagnosis.confidence} />
      </div>
      <p>{diagnosis.reasoning}</p>
      <p className="muted">Contributing specialists: {diagnosis.contributing_specialists.join(", ")}</p>
      <button type="button" onClick={() => setEditing(true)}>
        Edit diagnosis
      </button>
    </div>
  );
}

export default function ResultsView({ result, onDecision, decisionSubmitting, streaming }) {
  const [notes, setNotes] = useState("");
  const { diagnosis, treatment, safety, interaction_check: interactionCheck } = result;

  const decide = (decision, editedDiagnosis) => {
    onDecision(decision, notes, editedDiagnosis);
  };

  return (
    <div className="results">
      <div className="results-header">
        <h2>Case {result.case_id.slice(0, 8)}</h2>
        {streaming && !safety && <StatusBanner kind="info">Analyzing...</StatusBanner>}
        {safety &&
          (safety.flagged ? (
            <StatusBanner kind="critical">
              Flagged: {safety.reason}
              {safety.recommend_additional_tests && " — recommend additional tests"}
            </StatusBanner>
          ) : (
            <StatusBanner kind="good">Not flagged</StatusBanner>
          ))}
        {interactionCheck?.flagged && <StatusBanner kind="warning">Drug interaction warning</StatusBanner>}
      </div>

      <section>
        <h3>Specialist findings</h3>
        <div className="findings-grid">
          {result.specialist_findings.map((f, i) => (
            <div key={i} className="finding-card">
              <div className="finding-header">
                <span className="specialist-name">{f.specialist}</span>
                <Meter value={f.confidence} />
              </div>
              <p className="finding-name">{f.finding}</p>
              <p className="finding-reasoning">{f.reasoning}</p>
              {f.supporting_evidence.length > 0 && (
                <ul className="evidence-list">
                  {f.supporting_evidence.map((ev, j) => (
                    <li key={j}>{ev}</li>
                  ))}
                </ul>
              )}
            </div>
          ))}
          {streaming && result.specialist_findings.length < 5 && (
            <div className="finding-card placeholder">Waiting for remaining specialists...</div>
          )}
        </div>
      </section>

      {diagnosis && (
        <section>
          <h3>Diagnosis</h3>
          <DiagnosisCard diagnosis={diagnosis} onEdit={(edited) => decide("edited", edited)} />
        </section>
      )}

      {treatment && (
        <section>
          <h3>Treatment</h3>
          <div className="treatment-card">
            <ol>
              {treatment.steps.map((step, i) => (
                <li key={i}>{step}</li>
              ))}
            </ol>
            {treatment.referenced_guidelines.length > 0 && (
              <p className="muted">Guidelines: {treatment.referenced_guidelines.join(", ")}</p>
            )}
          </div>
        </section>
      )}

      {interactionCheck?.flagged && interactionCheck.warnings.length > 0 && (
        <section>
          <h3>Drug interaction warnings</h3>
          <div className="treatment-card interaction-card">
            <ul>
              {interactionCheck.warnings.map((w, i) => (
                <li key={i}>{w}</li>
              ))}
            </ul>
          </div>
        </section>
      )}

      {diagnosis && treatment && safety && (
        <section>
          <h3>Doctor decision</h3>
          {result.doctor_decision ? (
            <p>
              Decision: <strong>{result.doctor_decision}</strong>
              {result.doctor_notes && ` — ${result.doctor_notes}`}
            </p>
          ) : (
            <div className="decision-bar">
              <textarea
                placeholder="Notes (optional)"
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                rows={2}
              />
              <div className="decision-buttons">
                <button disabled={decisionSubmitting} onClick={() => decide("approved")}>
                  Approve
                </button>
                <button disabled={decisionSubmitting} onClick={() => decide("rejected")}>
                  Reject
                </button>
              </div>
              <p className="muted">Use "Edit diagnosis" above to submit an edited decision.</p>
            </div>
          )}
        </section>
      )}
    </div>
  );
}
