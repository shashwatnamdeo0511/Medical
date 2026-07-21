import { useState } from "react";
import { sampleCases } from "../sampleCases";

const emptyForm = {
  age: "",
  sex: "male",
  symptoms: "",
  heart_rate: "",
  bp_systolic: "",
  bp_diastolic: "",
  spo2: "",
  temperature_c: "",
  troponin_ng_ml: "",
  glucose_mg_dl: "",
  hemoglobin_g_dl: "",
  wbc_count: "",
  ecg_summary: "",
  imaging_findings_text: "",
  history: "",
  medications: "",
  allergies: "",
};

function toFormState(patientCase) {
  return {
    age: patientCase.age ?? "",
    sex: patientCase.sex ?? "male",
    symptoms: (patientCase.symptoms || []).join(", "),
    heart_rate: patientCase.vitals?.heart_rate ?? "",
    bp_systolic: patientCase.vitals?.bp_systolic ?? "",
    bp_diastolic: patientCase.vitals?.bp_diastolic ?? "",
    spo2: patientCase.vitals?.spo2 ?? "",
    temperature_c: patientCase.vitals?.temperature_c ?? "",
    troponin_ng_ml: patientCase.labs?.troponin_ng_ml ?? "",
    glucose_mg_dl: patientCase.labs?.glucose_mg_dl ?? "",
    hemoglobin_g_dl: patientCase.labs?.hemoglobin_g_dl ?? "",
    wbc_count: patientCase.labs?.wbc_count ?? "",
    ecg_summary: patientCase.ecg_summary ?? "",
    imaging_findings_text: patientCase.imaging_findings_text ?? "",
    history: patientCase.history ?? "",
    medications: (patientCase.medications || []).map((m) => m.name).join(", "),
    allergies: (patientCase.allergies || []).map((a) => a.substance).join(", "),
  };
}

function toPatientCase(form, imagingImageBase64) {
  const num = (v) => (v === "" || v === null || v === undefined ? null : Number(v));
  const csvList = (v) =>
    v
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);

  return {
    age: num(form.age) ?? 0,
    sex: form.sex,
    symptoms: csvList(form.symptoms),
    vitals: {
      heart_rate: num(form.heart_rate),
      bp_systolic: num(form.bp_systolic),
      bp_diastolic: num(form.bp_diastolic),
      spo2: num(form.spo2),
      temperature_c: num(form.temperature_c),
    },
    labs: {
      troponin_ng_ml: num(form.troponin_ng_ml),
      glucose_mg_dl: num(form.glucose_mg_dl),
      hemoglobin_g_dl: num(form.hemoglobin_g_dl),
      wbc_count: num(form.wbc_count),
    },
    ecg_summary: form.ecg_summary || null,
    imaging_findings_text: form.imaging_findings_text || null,
    imaging_image_base64: imagingImageBase64 || null,
    history: form.history || null,
    medications: csvList(form.medications).map((name) => ({ name })),
    allergies: csvList(form.allergies).map((substance) => ({ substance })),
  };
}

function readFileAsDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

export default function CaseForm({ onSubmit, submitting }) {
  const [form, setForm] = useState(emptyForm);
  const [imageDataUrl, setImageDataUrl] = useState(null);
  const [imageName, setImageName] = useState("");

  const set = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  const loadSample = (name) => {
    setForm(toFormState(sampleCases[name]));
    setImageDataUrl(null);
    setImageName("");
  };

  const handleImageChange = async (e) => {
    const file = e.target.files?.[0];
    if (!file) {
      setImageDataUrl(null);
      setImageName("");
      return;
    }
    setImageDataUrl(await readFileAsDataUrl(file));
    setImageName(file.name);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(toPatientCase(form, imageDataUrl));
  };

  return (
    <form className="case-form" onSubmit={handleSubmit}>
      <div className="sample-bar">
        <span>Load sample:</span>
        {Object.keys(sampleCases).map((name) => (
          <button type="button" key={name} onClick={() => loadSample(name)}>
            {name}
          </button>
        ))}
      </div>

      <fieldset>
        <legend>Patient</legend>
        <label>
          Age
          <input type="number" value={form.age} onChange={set("age")} required />
        </label>
        <label>
          Sex
          <select value={form.sex} onChange={set("sex")}>
            <option value="male">Male</option>
            <option value="female">Female</option>
            <option value="other">Other</option>
          </select>
        </label>
        <label className="wide">
          Symptoms (comma separated)
          <input type="text" value={form.symptoms} onChange={set("symptoms")} placeholder="chest pain, sweating" />
        </label>
      </fieldset>

      <fieldset>
        <legend>Vitals</legend>
        <label>
          Heart rate
          <input type="number" value={form.heart_rate} onChange={set("heart_rate")} />
        </label>
        <label>
          BP systolic
          <input type="number" value={form.bp_systolic} onChange={set("bp_systolic")} />
        </label>
        <label>
          BP diastolic
          <input type="number" value={form.bp_diastolic} onChange={set("bp_diastolic")} />
        </label>
        <label>
          SpO2
          <input type="number" value={form.spo2} onChange={set("spo2")} />
        </label>
        <label>
          Temperature (C)
          <input type="number" step="0.1" value={form.temperature_c} onChange={set("temperature_c")} />
        </label>
      </fieldset>

      <fieldset>
        <legend>Labs</legend>
        <label>
          Troponin (ng/mL)
          <input type="number" step="0.01" value={form.troponin_ng_ml} onChange={set("troponin_ng_ml")} />
        </label>
        <label>
          Glucose (mg/dL)
          <input type="number" value={form.glucose_mg_dl} onChange={set("glucose_mg_dl")} />
        </label>
        <label>
          Hemoglobin (g/dL)
          <input type="number" step="0.1" value={form.hemoglobin_g_dl} onChange={set("hemoglobin_g_dl")} />
        </label>
        <label>
          WBC count
          <input type="number" value={form.wbc_count} onChange={set("wbc_count")} />
        </label>
      </fieldset>

      <fieldset>
        <legend>Findings</legend>
        <label className="wide">
          ECG summary
          <input type="text" value={form.ecg_summary} onChange={set("ecg_summary")} />
        </label>
        <label className="wide">
          Imaging findings (text description)
          <input type="text" value={form.imaging_findings_text} onChange={set("imaging_findings_text")} />
        </label>
        <label className="wide">
          Imaging image (optional — X-ray, CT slice, etc.)
          <input type="file" accept="image/*" onChange={handleImageChange} />
          {imageName && <span className="file-hint">Attached: {imageName}</span>}
        </label>
        <label className="wide">
          History
          <textarea value={form.history} onChange={set("history")} rows={2} />
        </label>
      </fieldset>

      <fieldset>
        <legend>Medications &amp; allergies</legend>
        <label className="wide">
          Current medications (comma separated)
          <input type="text" value={form.medications} onChange={set("medications")} placeholder="aspirin, warfarin" />
        </label>
        <label className="wide">
          Allergies (comma separated)
          <input type="text" value={form.allergies} onChange={set("allergies")} placeholder="penicillin" />
        </label>
      </fieldset>

      <button type="submit" className="primary" disabled={submitting}>
        {submitting ? "Analyzing..." : "Submit case"}
      </button>
    </form>
  );
}
