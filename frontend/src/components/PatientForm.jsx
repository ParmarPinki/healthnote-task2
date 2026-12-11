import { Fragment, useState } from "react";
import {
  ArrowRight,
  FlaskConical,
  LoaderCircle,
  ShieldCheck,
  UserRound,
} from "lucide-react";
import { api, patientPayload } from "../api";
import Modal from "./Modal";

const empty = {
  full_name: "",
  date_of_birth: "",
  email: "",
  glucose: "",
  haemoglobin: "",
  cholesterol: "",
};
const fields = [
  ["full_name", "Full name", "e.g. Robyn Pears"],
  ["date_of_birth", "Date of birth", "dd/mm/yyyy"],
  ["email", "Email address", "name@domain.com"],
  ["glucose", "Glucose", "mg/dL"],
  ["haemoglobin", "Haemoglobin", "g/dL"],
  ["cholesterol", "Total cholesterol", "mg/dL"],
];

export default function PatientForm({
  patient,
  sample,
  onClose,
  onSaved,
  config,
}) {
  const [values, setValues] = useState(
    patient ? patientPayload(patient) : sample ? patientPayload(sample) : empty,
  );
  const [errors, setErrors] = useState({});
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  async function submit(event) {
    event.preventDefault();
    setSaving(true);
    setErrors({});
    setError("");
    try {
      const result = await api(
        patient ? `/patients/${patient.id}` : "/patients",
        { method: patient ? "PUT" : "POST", body: JSON.stringify(values) },
      );
      await onSaved(result.patient);
    } catch (e) {
      setErrors(e.fields || {});
      setError(e.message);
    } finally {
      setSaving(false);
    }
  }
  return (
    <Modal
      title={patient ? "Edit patient record" : "New patient record"}
      subtitle={
        sample
          ? `Task 2 · Test #${sample.test_number} · Original supplied values`
          : "Patient details and blood-test results, in one place."
      }
      onClose={onClose}
      locked={saving}
    >
      <form onSubmit={submit} noValidate>
        <div className="form-content">
          {error && (
            <div className="error-banner" role="alert">
              {error}
            </div>
          )}
          <div className="form-section-title">
            <UserRound size={17} /> Patient information
          </div>
          <div className="form-grid">
            {fields.map(([key, label, placeholder], index) => (
              <Fragment key={key}>
                {index === 3 && (
                  <div className="form-section-title lab-title">
                    <FlaskConical size={17} /> Blood-test results
                  </div>
                )}
                <div
                  className={`field ${index === 0 || index === 2 ? "span-two" : ""}`}
                >
                  <label htmlFor={key}>
                    {label}
                    {index > 2 && (
                      <span className="field-unit">{placeholder}</span>
                    )}
                  </label>
                  <input
                    id={key}
                    name={key}
                    value={values[key]}
                    placeholder={index > 2 ? "Enter value" : placeholder}
                    autoComplete={
                      key === "email"
                        ? "email"
                        : key === "full_name"
                          ? "name"
                          : "off"
                    }
                    inputMode={
                      index > 2
                        ? "decimal"
                        : key === "email"
                          ? "email"
                          : undefined
                    }
                    aria-invalid={!!errors[key]}
                    aria-describedby={errors[key] ? `${key}-error` : undefined}
                    onChange={(event) => {
                      setValues((v) => ({ ...v, [key]: event.target.value }));
                      setErrors((e) => ({ ...e, [key]: undefined }));
                    }}
                  />
                  {errors[key] && (
                    <small id={`${key}-error`} className="field-error">
                      {errors[key]}
                    </small>
                  )}
                  {key === "date_of_birth" && !errors[key] && (
                    <small>
                      Use dd/mm/yyyy. Imported dd.mm.yyyy is accepted.
                    </small>
                  )}
                </div>
              </Fragment>
            ))}
          </div>
          <div className="privacy-note">
            <ShieldCheck size={19} />
            <span>
              {config?.ai_provider === "gemini"
                ? "Only age and lab values go to Gemini. Name, email and exact birth date stay in MySQL."
                : "Offline demo: local rules generate the remarks. No patient data is sent to an AI service."}
            </span>
          </div>
        </div>
        <footer className="modal-footer">
          <button
            type="button"
            className="button secondary"
            onClick={onClose}
            disabled={saving}
          >
            Cancel
          </button>
          <button className="button primary" type="submit" disabled={saving}>
            {saving ? (
              <LoaderCircle className="spin" size={17} />
            ) : (
              <ArrowRight size={17} />
            )}{" "}
            {saving
              ? "Saving & analysing…"
              : patient
                ? "Save changes"
                : "Save & analyse"}
          </button>
        </footer>
      </form>
    </Modal>
  );
}
