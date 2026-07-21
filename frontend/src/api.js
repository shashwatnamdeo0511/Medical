const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function request(path, options) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`${res.status} ${res.statusText}: ${body}`);
  }
  return res.json();
}

export function submitCase(patientCase) {
  return request("/cases", {
    method: "POST",
    body: JSON.stringify(patientCase),
  });
}

export function getCase(caseId) {
  return request(`/cases/${caseId}`);
}

export function submitDecision(caseId, decision, notes) {
  return request(`/cases/${caseId}/decision`, {
    method: "POST",
    body: JSON.stringify({ decision, notes: notes || null }),
  });
}
