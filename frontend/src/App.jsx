import { useEffect, useRef, useState } from "react";
import CaseForm from "./components/CaseForm";
import ResultsView from "./components/ResultsView";
import { submitCase, submitDecision } from "./api";
import "./App.css";

export default function App() {
  const [result, setResult] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [decisionSubmitting, setDecisionSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const resultsRef = useRef(null);

  useEffect(() => {
    if (result) {
      resultsRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [result?.case_id]);

  const handleSubmit = async (patientCase) => {
    setSubmitting(true);
    setError(null);
    try {
      const res = await submitCase(patientCase);
      setResult(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleDecision = async (decision, notes) => {
    setDecisionSubmitting(true);
    setError(null);
    try {
      const res = await submitDecision(result.case_id, decision, notes);
      setResult(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setDecisionSubmitting(false);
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
        <CaseForm onSubmit={handleSubmit} submitting={submitting} />
        {result && (
          <div ref={resultsRef}>
            <ResultsView
              result={result}
              onDecision={handleDecision}
              decisionSubmitting={decisionSubmitting}
            />
          </div>
        )}
      </div>
    </div>
  );
}
