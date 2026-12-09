import { useEffect, useRef, useState } from "react";
import CaseForm from "./components/CaseForm";
import ResultsView from "./components/ResultsView";
import CaseHistory from "./components/CaseHistory";
import { streamCase, submitDecision, getCase, listCases, askFollowUp } from "./api";
import "./App.css";

const emptyPartialResult = {
  case_id: "pending",
  specialist_findings: [],
  diagnosis: null,
  treatment: null,
  safety: null,
  interaction_check: null,
  disagreement: null,
  follow_ups: [],
  doctor_decision: null,
  doctor_notes: null,
};

export default function App() {
  const [result, setResult] = useState(null);
  const [streaming, setStreaming] = useState(false);
  const [decisionSubmitting, setDecisionSubmitting] = useState(false);
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState(null);
  const [history, setHistory] = useState([]);
  const resultsRef = useRef(null);

  const refreshHistory = async () => {
    try {
      setHistory(await listCases());
    } catch {
      // history rail is best-effort; a failure here shouldn't block the main flow
    }
  };

  useEffect(() => {
    refreshHistory();
  }, []);

  useEffect(() => {
    if (result) {
      resultsRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [result?.case_id]);

  const handleSubmit = async (patientCase) => {
    setStreaming(true);
    setError(null);
    setResult({ ...emptyPartialResult });

    try {
      await streamCase(patientCase, ({ type, data }) => {
        if (type === "node") {
          const output = data.output || {};
          setResult((prev) => ({
            ...prev,
            specialist_findings: output.specialist_findings
              ? [...prev.specialist_findings, ...output.specialist_findings]
              : prev.specialist_findings,
            diagnosis: output.diagnosis || prev.diagnosis,
            treatment: output.treatment || prev.treatment,
            interaction_check: output.interaction_check || prev.interaction_check,
            safety: output.safety || prev.safety,
            disagreement: output.disagreement || prev.disagreement,
          }));
        } else if (type === "done") {
          setResult(data);
          refreshHistory();
        } else if (type === "error") {
          setError(data.message);
          setResult(null);
        }
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setStreaming(false);
    }
  };

  const handleDecision = async (decision, notes, editedDiagnosis) => {
    setDecisionSubmitting(true);
    setError(null);
    try {
      const res = await submitDecision(result.case_id, decision, notes, editedDiagnosis);
      setResult(res);
      refreshHistory();
    } catch (err) {
      setError(err.message);
    } finally {
      setDecisionSubmitting(false);
    }
  };

  const handleAsk = async (question) => {
    setAsking(true);
    setError(null);
    try {
      setResult(await askFollowUp(result.case_id, question));
    } catch (err) {
      setError(err.message);
    } finally {
      setAsking(false);
    }
  };

  const handleSelectCase = async (caseId) => {
    setError(null);
    try {
      setResult(await getCase(caseId));
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="app">
      <header>
        <h1>Multi-Agent Medical Diagnosis</h1>
        <p className="subtitle">Clinical decision-support MVP — not for autonomous use</p>
      </header>

      {error && <div className="error-banner">{error}</div>}

      <div className="layout">
        <div className="left-rail">
          <CaseForm onSubmit={handleSubmit} submitting={streaming} />
          <CaseHistory cases={history} activeCaseId={result?.case_id} onSelect={handleSelectCase} />
        </div>
        {result && (
          <div className="results-wrapper" ref={resultsRef}>
            <ResultsView
              key={result.case_id}
              result={result}
              onDecision={handleDecision}
              decisionSubmitting={decisionSubmitting}
              onAsk={handleAsk}
              asking={asking}
              streaming={streaming}
            />
          </div>
        )}
      </div>
    </div>
  );
}
