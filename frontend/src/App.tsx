import { useState } from "react";
import "./App.css";

type Diagnosis = {
  case_id: string;
  root_cause: string;
  supporting_evidence: string[];
  confidence: number;
  recommended_actions: string[];
  uncertainty: string[];
  requires_human_review: boolean;
};

const API_BASE_URL = "http://127.0.0.1:8000";

function App() {
  const [caseId, setCaseId] = useState("CASE-001");
  const [utilization, setUtilization] = useState("96");
  const [loading, setLoading] = useState(false);
  const [diagnosis, setDiagnosis] = useState<Diagnosis | null>(null);
  const [error, setError] = useState("");

  async function runDiagnosis() {
    setLoading(true);
    setError("");
    setDiagnosis(null);

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/v1/diagnose`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            case_id: caseId,
            evidence: [
              {
                source: "SNMP",
                category: "Interface",
                observation: "Interface utilization",
                value: `${utilization}%`,
              },
            ],
          }),
        },
      );

      if (!response.ok) {
        const body = await response.json().catch(() => null);

        throw new Error(
          body?.detail ?? "Unable to complete diagnosis.",
        );
      }

      const result: Diagnosis = await response.json();
      setDiagnosis(result);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "An unexpected error occurred.",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">N</div>

          <div>
            <h1>NetSage AI</h1>
            <span>Network Intelligence</span>
          </div>
        </div>

        <nav className="navigation">
          <button className="nav-item active">
            <span>⌂</span>
            Dashboard
          </button>

          <button className="nav-item">
            <span>◈</span>
            Diagnoses
          </button>

          <button className="nav-item">
            <span>✓</span>
            Reviews
          </button>
        </nav>

        <div className="sidebar-footer">
          <div className="system-status">
            <span className="status-dot" />
            <div>
              <strong>System operational</strong>
              <span>AI services connected</span>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="eyebrow">NETWORK OPERATIONS</p>
            <h2>Diagnosis Dashboard</h2>
          </div>

          <div className="topbar-status">
            <span className="status-dot" />
            API Online
          </div>
        </header>

        <section className="hero">
          <div>
            <p className="eyebrow">AI-POWERED TROUBLESHOOTING</p>

            <h3>
              Understand network problems
              <br />
              before they become outages.
            </h3>

            <p className="hero-description">
              Combine network evidence with deterministic rules
              and AI reasoning to identify root causes and
              recommended remediation actions.
            </p>
          </div>

          <div className="hero-badge">
            <span>AI</span>
            Explainable diagnosis
          </div>
        </section>

        <section className="workspace">
          <div className="panel diagnosis-panel">
            <div className="panel-header">
              <div>
                <p className="eyebrow">NEW DIAGNOSIS</p>
                <h3>Analyze network evidence</h3>
              </div>

              <span className="panel-number">01</span>
            </div>

            <div className="form-grid">
              <label>
                <span>Case ID</span>

                <input
                  value={caseId}
                  onChange={(event) =>
                    setCaseId(event.target.value)
                  }
                  placeholder="CASE-001"
                />
              </label>

              <label>
                <span>Interface utilization</span>

                <div className="input-with-unit">
                  <input
                    type="number"
                    min="0"
                    max="100"
                    value={utilization}
                    onChange={(event) =>
                      setUtilization(event.target.value)
                    }
                  />

                  <span>%</span>
                </div>
              </label>
            </div>

            <div className="evidence-card">
              <div className="evidence-icon">SNMP</div>

              <div>
                <strong>Interface utilization</strong>
                <span>
                  Source: SNMP · Category: Interface
                </span>
              </div>

              <strong className="evidence-value">
                {utilization}%
              </strong>
            </div>

            {error && (
              <div className="error-message">
                <strong>Diagnosis failed</strong>
                <span>{error}</span>
              </div>
            )}

            <button
              className="primary-button"
              onClick={runDiagnosis}
              disabled={loading}
            >
              {loading ? "Analyzing..." : "Run AI Diagnosis"}
              {!loading && <span>→</span>}
            </button>
          </div>

          <div className="panel result-panel">
            <div className="panel-header">
              <div>
                <p className="eyebrow">DIAGNOSIS RESULT</p>
                <h3>AI assessment</h3>
              </div>

              <span className="panel-number">02</span>
            </div>

            {!diagnosis && !loading && (
              <div className="empty-result">
                <div className="empty-icon">✦</div>

                <h4>Ready for analysis</h4>

                <p>
                  Submit network evidence to generate an
                  explainable diagnosis.
                </p>
              </div>
            )}

            {loading && (
              <div className="empty-result">
                <div className="loading-ring" />

                <h4>Analyzing evidence</h4>

                <p>
                  NetSage AI is evaluating the network
                  evidence and diagnostic rules.
                </p>
              </div>
            )}

            {diagnosis && (
              <div className="result-content">
                <div className="result-summary">
                  <div>
                    <span className="result-label">
                      ROOT CAUSE
                    </span>

                    <h4>{diagnosis.root_cause}</h4>
                  </div>

                  <div className="confidence">
                    <strong>
                      {Math.round(diagnosis.confidence * 100)}%
                    </strong>
                    <span>Confidence</span>
                  </div>
                </div>

                <div className="result-section">
                  <span className="result-label">
                    SUPPORTING EVIDENCE
                  </span>

                  <ul>
                    {diagnosis.supporting_evidence.map(
                      (item, index) => (
                        <li key={index}>{item}</li>
                      ),
                    )}
                  </ul>
                </div>

                <div className="result-section">
                  <span className="result-label">
                    RECOMMENDED ACTIONS
                  </span>

                  <ol>
                    {diagnosis.recommended_actions.map(
                      (item, index) => (
                        <li key={index}>{item}</li>
                      ),
                    )}
                  </ol>
                </div>

                {diagnosis.uncertainty.length > 0 && (
                  <div className="uncertainty">
                    <span>!</span>

                    <div>
                      <strong>Uncertainty</strong>

                      {diagnosis.uncertainty.map(
                        (item, index) => (
                          <p key={index}>{item}</p>
                        ),
                      )}
                    </div>
                  </div>
                )}

                <div className="review-status">
                  <span className="review-icon">✓</span>

                  <div>
                    <strong>
                      Human review{" "}
                      {diagnosis.requires_human_review
                        ? "required"
                        : "not required"}
                    </strong>

                    <span>
                      AI recommendations should be validated
                      before remediation.
                    </span>
                  </div>
                </div>
              </div>
            )}
          </div>
        </section>

        <footer className="footer">
          <span>NetSage AI · Network Intelligence Platform</span>
          <span>v0.1.0</span>
        </footer>
      </main>
    </div>
  );
}

export default App;