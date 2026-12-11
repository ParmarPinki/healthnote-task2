import { useState } from "react";
import { Edit3, RefreshCw, Sparkles } from "lucide-react";
import { api } from "../api";
import Modal from "./Modal";

export function Status({ patient }) {
  const label =
    {
      routine: "Routine review",
      review: "Review suggested",
      priority: "Prompt review",
      unknown: "Analysis unavailable",
    }[patient.review_priority] || "Unknown";
  return (
    <span className={`badge ${patient.review_priority}`}>
      <span className="status-dot" />
      {label}
    </span>
  );
}

export default function PatientDetail({ patient, onClose, onEdit, onRefresh }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  async function retry() {
    setBusy(true);
    setError("");
    try {
      const data = await api(`/patients/${patient.id}/predict`, {
        method: "POST",
      });
      await onRefresh(data.patient);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <Modal
      title={patient.full_name}
      subtitle={`Patient #${String(patient.id).padStart(4, "0")} · Record details`}
      onClose={onClose}
      locked={busy}
    >
      <div className="form-content">
        <div className="detail-meta">
          <div>
            <small>Date of birth</small>
            <strong>{patient.date_of_birth}</strong>
          </div>
          <div>
            <small>Email address</small>
            <strong>{patient.email}</strong>
          </div>
        </div>
        <div className="lab-cards">
          {[
            ["Glucose", "glucose", "mg/dL"],
            ["Haemoglobin", "haemoglobin", "g/dL"],
            ["Cholesterol", "cholesterol", "mg/dL"],
          ].map(([label, key, unit]) => (
            <div key={key}>
              <small>{label}</small>
              <strong>
                {patient[key]} <span>{unit}</span>
              </strong>
            </div>
          ))}
        </div>
        <div className="remarks-panel">
          <div className="remarks-heading">
            <h3>
              <Sparkles size={17} />{" "}
              {patient.ai_status === "demo"
                ? "Offline demonstration remarks"
                : "AI-generated remarks"}
            </h3>
            <Status patient={patient} />
          </div>
          <p>{patient.remarks}</p>
          <small>
            {patient.ai_provider === "gemini" ? "Gemini" : "Local rules"} ·{" "}
            {patient.ai_model} ·{" "}
            {new Date(`${patient.ai_generated_at}Z`).toLocaleString()}
          </small>
        </div>
        <p className="clinical-note">
          Educational screening only. These values cannot confirm or rule out
          disease. Fasting status, sex, symptoms and clinical history are not
          collected.
        </p>
        {error && (
          <p className="field-error" role="alert">
            {error}
          </p>
        )}
      </div>
      <footer className="modal-footer">
        <button className="button secondary" onClick={retry} disabled={busy}>
          <RefreshCw size={16} className={busy ? "spin" : ""} />
          {busy ? "Analysing…" : "Regenerate remarks"}
        </button>
        <button className="button primary" onClick={onEdit} disabled={busy}>
          <Edit3 size={16} />
          Edit record
        </button>
      </footer>
    </Modal>
  );
}
