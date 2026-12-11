import { useEffect, useState } from "react";
import {
  ArrowUpRight,
  Check,
  Download,
  LoaderCircle,
  Play,
  X,
} from "lucide-react";
import { api, patientPayload } from "../api";

export default function TaskCases({ onTry, onChanged, config }) {
  const [cases, setCases] = useState([]);
  const [results, setResults] = useState({});
  const [running, setRunning] = useState(false);
  const [error, setError] = useState("");
  useEffect(() => {
    api("/task-cases")
      .then((data) => setCases(data.cases))
      .catch((e) => setError(e.message));
  }, []);
  async function run() {
    setRunning(true);
    setResults({});
    setError("");
    for (const item of cases) {
      try {
        const data = await api("/patients", {
          method: "POST",
          body: JSON.stringify(patientPayload(item)),
        });
        setResults((old) => ({
          ...old,
          [item.test_number]: {
            status: "created",
            id: data.patient.id,
            ai_status: data.patient.ai_status,
          },
        }));
      } catch (e) {
        setResults((old) => ({
          ...old,
          [item.test_number]: {
            status: "rejected",
            http_status: e.status,
            errors: e.fields,
            message: e.message,
          },
        }));
      }
    }
    await onChanged();
    setRunning(false);
  }
  function download() {
    const blob = new Blob(
      [
        JSON.stringify(
          {
            provider: config?.ai_provider,
            recorded_at: new Date().toISOString(),
            cases,
            results,
          },
          null,
          2,
        ),
      ],
      { type: "application/json" },
    );
    const href = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = href;
    link.download = "task2-results.json";
    link.click();
    URL.revokeObjectURL(href);
  }
  const created = Object.values(results).filter(
    (r) => r.status === "created",
  ).length;
  const rejected = Object.values(results).filter(
    (r) => r.status === "rejected",
  ).length;
  return (
    <>
      <div className="section-heading">
        <div>
          <span className="eyebrow">ASSIGNMENT WORKSPACE</span>
          <h1>
            Task 2 verification<span className="heading-dot">.</span>
          </h1>
          <p>The ten supplied records, preserved exactly as given.</p>
        </div>
        <button
          className="button primary"
          onClick={run}
          disabled={running || !cases.length}
        >
          {running ? (
            <LoaderCircle size={17} className="spin" />
          ) : (
            <Play size={17} />
          )}{" "}
          {running ? "Running test cases…" : "Run all 10 cases"}
        </button>
      </div>
      <div className="info-banner">
        <strong>Before you run</strong>
        <span>
          Use an empty database for the expected result: 6 created and 4
          rejected. Re-running never overwrites records; existing patients are
          reported as duplicates. Dates with dots are accepted and displayed
          with slashes.
        </span>
      </div>
      {error && (
        <div className="error-banner" role="alert">
          {error}
        </div>
      )}
      <section className="panel">
        <div className="panel-toolbar">
          <h2>
            Original test cases <span className="count-chip">10</span>
          </h2>
          <button
            className="button text-button"
            onClick={download}
            disabled={!Object.keys(results).length}
          >
            <Download size={16} />
            Export results
          </button>
        </div>
        <div className="table-scroll">
          <table className="case-table">
            <thead>
              <tr>
                <th>#</th>
                <th>Patient</th>
                <th>Date of birth</th>
                <th>Email</th>
                <th>Glucose</th>
                <th>Hb</th>
                <th>Chol.</th>
                <th>Result / explanation</th>
                <th>
                  <span className="sr-only">Actions</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {cases.map((item) => (
                <tr key={item.test_number}>
                  <td className="muted">
                    {String(item.test_number).padStart(2, "0")}
                  </td>
                  <td>
                    <strong>{item.full_name}</strong>
                  </td>
                  <td>{item.date_of_birth}</td>
                  <td>{item.email}</td>
                  <td>{item.glucose}</td>
                  <td>{item.haemoglobin}</td>
                  <td>{item.cholesterol}</td>
                  <td className="case-result">
                    {results[item.test_number] ? (
                      results[item.test_number].status === "created" ? (
                        <span className="result-pass">
                          <Check size={15} />
                          Created ·{" "}
                          {results[item.test_number].ai_status === "complete"
                            ? "live AI"
                            : results[item.test_number].ai_status}
                        </span>
                      ) : (
                        <span className="result-fail">
                          <X size={15} />
                          <span>
                            {Object.values(
                              results[item.test_number].errors || {},
                            ).join(" ") || results[item.test_number].message}
                          </span>
                        </span>
                      )
                    ) : (
                      <span className="muted">Not run</span>
                    )}
                  </td>
                  <td>
                    <button
                      className="icon-button"
                      aria-label={`Try test ${item.test_number}`}
                      onClick={() => onTry(item)}
                      disabled={running}
                    >
                      <ArrowUpRight size={18} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="table-footer">
          <span>
            {Object.keys(results).length
              ? `${created} created · ${rejected} rejected · ${10 - created - rejected} remaining`
              : "Each case uses the same create API as the patient form."}
          </span>
          <span>Values are never corrected automatically</span>
        </div>
      </section>
      <div className="task-notes">
        <div>
          <span className="step-number">01</span>
          <h3>Explain the errors</h3>
          <p>
            #2: incomplete email. #4: November has no 31st. #6: duplicate
            patient. #8: future date and invalid email.
          </p>
        </div>
        <div>
          <span className="step-number">02</span>
          <h3>Demonstrate an edit</h3>
          <p>
            Open any valid patient, choose Edit record and change the email to
            gokul@infocare.com.
          </p>
        </div>
        <div>
          <span className="step-number">03</span>
          <h3>Demonstrate a deletion</h3>
          <p>
            Delete one record, confirm the action, then show the updated patient
            list. Six valid records become five.
          </p>
        </div>
      </div>
    </>
  );
}
