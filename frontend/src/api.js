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

export function listCases() {
  return request("/cases");
}

export function askFollowUp(caseId, question) {
  return request(`/cases/${caseId}/ask`, {
    method: "POST",
    body: JSON.stringify({ question }),
  });
}

export function submitDecision(caseId, decision, notes, editedDiagnosis) {
  return request(`/cases/${caseId}/decision`, {
    method: "POST",
    body: JSON.stringify({
      decision,
      notes: notes || null,
      edited_diagnosis: editedDiagnosis || null,
    }),
  });
}

// Streams a case submission over SSE. `onEvent` is called with
// { type: "node" | "done", data: {...} } as each event arrives.
export async function streamCase(patientCase, onEvent) {
  const res = await fetch(`${BASE_URL}/cases/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(patientCase),
  });
  if (!res.ok || !res.body) {
    const body = await res.text();
    throw new Error(`${res.status} ${res.statusText}: ${body}`);
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    let boundary;
    while ((boundary = buffer.indexOf("\n\n")) !== -1) {
      const rawEvent = buffer.slice(0, boundary);
      buffer = buffer.slice(boundary + 2);

      let type = "message";
      let data = null;
      for (const line of rawEvent.split("\n")) {
        if (line.startsWith("event:")) type = line.slice(6).trim();
        else if (line.startsWith("data:")) data = line.slice(5).trim();
      }
      if (data !== null) {
        onEvent({ type, data: JSON.parse(data) });
      }
    }
  }
}
