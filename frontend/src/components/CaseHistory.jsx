export default function CaseHistory({ cases, activeCaseId, onSelect }) {
  return (
    <div className="case-history">
      <h3>Case history</h3>
      {cases.length === 0 ? (
        <p className="muted">No cases yet.</p>
      ) : (
        <ul>
          {cases.map((c) => (
            <li key={c.case_id}>
              <button
                type="button"
                className={`history-item${c.case_id === activeCaseId ? " active" : ""}`}
                onClick={() => onSelect(c.case_id)}
              >
                <span className="history-condition">{c.condition}</span>
                <span className="history-meta">
                  <span>{c.confidence.toFixed(0)}%</span>
                  {c.flagged && <span className="history-flag">flagged</span>}
                  {c.doctor_decision && <span className="history-decision">{c.doctor_decision}</span>}
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
