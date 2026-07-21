import { useState } from "react";

function ConfidenceBar({ value }) {
  return (
    <div className="confidence-bar">
      <div className="confidence-fill" style={{ width: `${value}%` }} />
      <span>{value.toFixed(0)}%</span>
    </div>
  );
}

export default function ResultsView({ result, onDecision, decisionSubmitting }) {
  const [notes, setNotes] = useState("");

  const decide = (decision) => {
    onDecision(decision, notes);
  };

  return (
    <div className="results">
      <div className="results-header">
        <h2>Case {result.case_id.slice(0, 8)}</h2>
        {result.safety.flagged ? (
          <div className="safety-banner flagged">
            Flagged: {result.safety.reason}
            {result.safety.recommend_additional_tests && " — recommend additional tests"}
          </div>
        ) : (
          <div className="safety-banner ok">Not flagged</div>
        )}
      </div>

      <section>
        <h3>Specialist findings</h3>
        <div className="findings-grid">
          {result.specialist_findings.map((f, i) => (
            <div key={i} className="finding-card">
              <div className="finding-header">
                <strong>{f.specialist}</strong>
                <ConfidenceBar value={f.confidence} />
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
        </div>
      </section>

      <section>
        <h3>Diagnosis</h3>
        <div className="diagnosis-card">
          <div className="finding-header">
            <strong>{result.diagnosis.condition}</strong>
            <ConfidenceBar value={result.diagnosis.confidence} />
          </div>
          <p>{result.diagnosis.reasoning}</p>
          <p className="muted">
            Contributing specialists: {result.diagnosis.contributing_specialists.join(", ")}
          </p>
        </div>
      </section>

      <section>
        <h3>Treatment</h3>
        <div className="treatment-card">
          <ol>
            {result.treatment.steps.map((step, i) => (
              <li key={i}>{step}</li>
            ))}
          </ol>
          {result.treatment.referenced_guidelines.length > 0 && (
            <p className="muted">Guidelines: {result.treatment.referenced_guidelines.join(", ")}</p>
          )}
        </div>
      </section>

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
              <button disabled={decisionSubmitting} onClick={() => decide("edited")}>
                Edited
              </button>
              <button disabled={decisionSubmitting} onClick={() => decide("rejected")}>
                Reject
              </button>
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
