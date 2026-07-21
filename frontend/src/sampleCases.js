export const sampleCases = {
  "STEMI (chest pain)": {
    age: 62,
    sex: "male",
    symptoms: ["chest pain", "shortness of breath", "sweating"],
    vitals: {
      heart_rate: 110,
      bp_systolic: 150,
      bp_diastolic: 95,
      spo2: 94,
      temperature_c: 37.0,
    },
    labs: { troponin_ng_ml: 2.8 },
    ecg_summary: "ST segment elevation in leads II, III, aVF",
    imaging_findings_text: null,
    history: "Hypertension, type 2 diabetes, smoker for 20 years",
  },
  Pneumonia: {
    age: 45,
    sex: "female",
    symptoms: ["fever", "cough", "shortness of breath"],
    vitals: {
      heart_rate: 98,
      spo2: 91,
      temperature_c: 38.9,
    },
    labs: { wbc_count: 15200 },
    ecg_summary: null,
    imaging_findings_text: "Right lower lobe consolidation with air bronchograms",
    history: null,
  },
};
