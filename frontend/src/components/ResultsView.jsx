import { useState } from "react";
import { CheckIcon, WarningIcon } from "./icons";
import { buildCaseNote, downloadCaseNote } from "../note";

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
      {diagnosis.provisional && <p className="provisional-tag">Provisional — specialists disagreed</p>}
      <p>{diagnosis.reasoning}</p>
      {diagnosis.alternatives?.length > 0 && (
        <ul className="differential-list">
          {diagnosis.alternatives.map((item, index) => (
            <li key={index}>
              <strong>{item.condition}</strong>
              <span className="muted"> ({Number(item.confidence).toFixed(0)}%)</span>
              <span> — {item.why_not_primary}</span>
            </li>
          ))}
        </ul>
      )}
      <p className="muted">Contributing specialists: {diagnosis.contributing_specialists.join(", ")}</p>
      <button type="button" onClick={() => setEditing(true)}>
        Edit diagnosis
      </button>
    </div>
  );
}

export default function ResultsView({ result, onDecision, decisionSubmitting, onAsk, asking, streaming }) {
  const [notes, setNotes] = useState("");
  const [question, setQuestion] = useState("");
  const [copyState, setCopyState] = useState("");
  const { diagnosis, treatment, safety, interaction_check: interactionCheck, disagreement } = result;
  const canExport = result.doctor_decision === "approved" || result.doctor_decision === "edited";
  const canAsk = !streaming && result.case_id && result.case_id !== "pending" && diagnosis;

  const decide = (decision, editedDiagnosis) => {
    onDecision(decision, notes, editedDiagnosis);
  };

  const copyNote = async () => {
    const text = buildCaseNote(result);
    try {
      await navigator.clipboard.writeText(text);
      setCopyState("Copied");
      return;
    } catch {
      const area = document.createElement("textarea");
      area.value = text;
      document.body.appendChild(area);
      area.select();
      const copied = document.execCommand("copy");
      area.remove();
      setCopyState(copied ? "Copied" : "Could not copy");
    }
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

      {safety?.recommend_additional_tests && safety.suggested_tests?.length > 0 && (
        <section>
          <h3>Tests to order</h3>
          <div className="treatment-card">
            <ul className="test-list">
              {safety.suggested_tests.map((test) => (
                <li key={test.name}>
                  <span className="test-kind">{test.kind}</span>
                  <strong>{test.name}</strong>
                  <span className="muted"> — {test.reason}</span>
                </li>
              ))}
            </ul>
          </div>
        </section>
      )}

      {disagreement && (
        <section>
          <h3>Specialist disagreement</h3>
          <div className="treatment-card disagreement-card">
            <p>{disagreement.summary}</p>
            <ul className="test-list">
              <li>
                <span className="test-kind">cardiology</span>
                <strong>{disagreement.left_condition}</strong>
                <span className="muted"> ({Number(disagreement.left_confidence).toFixed(0)}%)</span>
              </li>
              <li>
                <span className="test-kind">general</span>
                <strong>{disagreement.right_condition}</strong>
                <span className="muted"> ({Number(disagreement.right_confidence).toFixed(0)}%)</span>
              </li>
            </ul>
          </div>
        </section>
      )}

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
            <div className="decision-bar">
              <p>
                Decision: <strong>{result.doctor_decision}</strong>
                {result.doctor_notes && ` — ${result.doctor_notes}`}
              </p>
              {canExport && (
                <div className="decision-buttons">
                  <button type="button" onClick={copyNote}>
                    Copy note
                  </button>
                  <button type="button" onClick={() => downloadCaseNote(result)}>
                    Download note
                  </button>
                  {copyState && <span className="muted">{copyState}</span>}
                </div>
              )}
            </div>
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

      {canAsk && (
        <section>
          <h3>Follow-up question</h3>
          <form
            className="decision-bar"
            onSubmit={(event) => {
              event.preventDefault();
              const trimmed = question.trim();
              if (!trimmed || asking) return;
              onAsk(trimmed);
              setQuestion("");
            }}
          >
            <textarea
              placeholder='Ask about this case, e.g. "why not PE?"'
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              rows={2}
            />
            <div className="decision-buttons">
              <button className="primary" type="submit" disabled={asking || !question.trim()}>
                {asking ? "Asking..." : "Ask"}
              </button>
            </div>
          </form>
          {(result.follow_ups || []).map((item, index) => (
            <div key={index} className="treatment-card follow-up-card">
              <p>
                <strong>{item.question}</strong>
              </p>
              <p>{item.answer}</p>
              {item.supporting_evidence?.length > 0 && (
                <ul className="evidence-list">
                  {item.supporting_evidence.map((evidence, evidenceIndex) => (
                    <li key={evidenceIndex}>{evidence}</li>
                  ))}
                </ul>
              )}
            </div>
          ))}
        </section>
      )}
    </div>
  );
}
