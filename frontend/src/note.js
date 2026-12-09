function line(label, value) {
  if (value === null || value === undefined || value === "") return null;
  return `${label}: ${value}`;
}

function list(items) {
  return items.filter(Boolean);
}

function patientLines(patient) {
  const vitals = patient.vitals || {};
  const labs = patient.labs || {};
  return list([
    line("Age", patient.age),
    line("Sex", patient.sex),
    line("Symptoms", (patient.symptoms || []).join(", ")),
    line("Heart rate", vitals.heart_rate),
    line("Blood pressure", vitals.bp_systolic ? `${vitals.bp_systolic}/${vitals.bp_diastolic ?? "—"}` : null),
    line("SpO2", vitals.spo2),
    line("Temperature (C)", vitals.temperature_c),
    line("Troponin (ng/mL)", labs.troponin_ng_ml),
    line("Glucose (mg/dL)", labs.glucose_mg_dl),
    line("Hemoglobin (g/dL)", labs.hemoglobin_g_dl),
    line("WBC", labs.wbc_count),
    line("CRP (mg/L)", labs.crp_mg_l),
    line("D-dimer (ng/mL)", labs.d_dimer_ng_ml),
    line("ECG", patient.ecg_summary),
    line("Imaging", patient.imaging_findings_text),
    line("History", patient.history),
    line("Medications", (patient.medications || []).map((item) => item.name).join(", ")),
    line("Allergies", (patient.allergies || []).map((item) => item.substance).join(", ")),
  ]);
}

export function buildCaseNote(result) {
  const diagnosis = result.diagnosis;
  const treatment = result.treatment;
  const safety = result.safety;
  const interaction = result.interaction_check;
  const patient = result.patient_case || {};
  const alternatives = diagnosis?.alternatives || [];
  const sections = [
    "Clinical decision-support note",
    `Case: ${result.case_id}`,
    "",
    "Patient",
    ...patientLines(patient),
    "",
    "Diagnosis",
    diagnosis
      ? `${diagnosis.condition} (${Number(diagnosis.confidence).toFixed(0)}%${diagnosis.provisional ? ", provisional" : ""})`
      : "None recorded",
    diagnosis?.reasoning || null,
    "",
    "Differential",
    ...(alternatives.length
      ? alternatives.map(
          (item) => `- ${item.condition} (${Number(item.confidence).toFixed(0)}%): ${item.why_not_primary}`,
        )
      : ["None recorded"]),
  ];

  if (result.disagreement) {
    sections.push("", "Specialist disagreement", result.disagreement.summary);
  }

  sections.push(
    "",
    "Plan",
    ...((treatment?.steps || []).length
      ? treatment.steps.map((step, index) => `${index + 1}. ${step}`)
      : ["None recorded"]),
    "",
    "Warnings",
  );

  const warnings = [];
  if (safety?.flagged && safety.reason) warnings.push(safety.reason);
  for (const test of safety?.suggested_tests || []) {
    warnings.push(`Order ${test.name} (${test.kind}): ${test.reason}`);
  }
  for (const caution of treatment?.cautions || []) warnings.push(caution);
  for (const warning of interaction?.warnings || []) warnings.push(warning);
  sections.push(...(warnings.length ? warnings.map((item) => `- ${item}`) : ["None recorded"]));

  sections.push(
    "",
    "Doctor decision",
    result.doctor_decision || "None recorded",
    result.doctor_notes ? `Notes: ${result.doctor_notes}` : null,
  );

  return sections.filter((item) => item !== null).join("\n");
}

export function downloadCaseNote(result) {
  const text = buildCaseNote(result);
  const blob = new Blob([text], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `case-${String(result.case_id).slice(0, 8)}-note.txt`;
  link.click();
  URL.revokeObjectURL(url);
  return text;
}
