import { useEffect, useMemo, useState } from "react";
import type {
  ChangeEvent,
  FormEvent,
} from "react";
import "./App.css";

type Case = {
  case_id: string;
  title: string;
  device_type: string;
  symptoms: string[];
  evidence: Record<string, string>;
  rule_ids: string[];
  expected_root_cause: string | null;
  expected_action: string | null;
  osi_layer?: string | null;
  concept?: string | null;
  severity?: string | null;
  topology_note?: string | null;
  show_output?: string | null;
};

type Diagnosis = {
  diagnosis_id: number | null;
  case_id: string;
  root_cause: string;
  supporting_evidence: string[];
  confidence: number;
  recommended_actions: string[];
  uncertainty: string[];
  requires_human_review: boolean;
};

type Evidence = {
  source: string;
  category: string;
  observation: string;
  value: string;
};

type Review = {
  diagnosis_id: number;
  approved: boolean;
  notes: string | null;
  reviewed_at: string;
};

const API_BASE_URL = "http://127.0.0.1:8000";

function App() {
  const [cases, setCases] = useState<Case[]>([]);
  const [casesLoading, setCasesLoading] =
    useState(true);
  const [casesError, setCasesError] =
    useState("");

  const [caseId, setCaseId] = useState("");
  const [title, setTitle] = useState("");
  const [deviceType, setDeviceType] =
    useState("router");
  const [symptoms, setSymptoms] = useState("");

  const [source, setSource] = useState("CLI");
  const [category, setCategory] =
    useState("Network");
  const [observation, setObservation] =
    useState("");
  const [value, setValue] = useState("");

  const [diagnosis, setDiagnosis] =
    useState<Diagnosis | null>(null);

  const [review, setReview] =
    useState<Review | null>(null);

  const [reviewNotes, setReviewNotes] =
    useState("");

  const [reviewLoading, setReviewLoading] =
    useState(false);

  const [reviewError, setReviewError] =
    useState("");

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  /*
   * =========================================================
   * LOAD CASE LIBRARY
   * =========================================================
   */

  useEffect(() => {
    async function loadCases() {
      setCasesLoading(true);
      setCasesError("");

      try {
        const response = await fetch(
          `${API_BASE_URL}/api/v1/cases`,
        );

        if (!response.ok) {
          throw new Error(
            "Unable to load the troubleshooting case library.",
          );
        }

        const rawData: unknown =
          await response.json();

        let data: Case[];

        if (Array.isArray(rawData)) {
          data = rawData as Case[];
        } else if (
          typeof rawData === "object" &&
          rawData !== null &&
          "value" in rawData &&
          Array.isArray(
            (rawData as {
              value: unknown;
            }).value,
          )
        ) {
          data = (
            rawData as {
              value: Case[];
            }
          ).value;
        } else {
          throw new Error(
            "The case library returned an invalid response.",
          );
        }

        setCases(data);

        if (data.length > 0) {
          setCaseId(data[0].case_id);
        }
      } catch (err) {
        setCasesError(
          err instanceof Error
            ? err.message
            : "Unable to connect to the NetSage API.",
        );
      } finally {
        setCasesLoading(false);
      }
    }

    void loadCases();
  }, []);

  /*
   * =========================================================
   * POPULATE SELECTED CASE
   * =========================================================
   */

  useEffect(() => {
    if (
      !caseId ||
      cases.length === 0
    ) {
      return;
    }

    const selectedCase =
      cases.find(
        (item) =>
          item.case_id === caseId,
      );

    if (!selectedCase) {
      return;
    }

    setTitle(selectedCase.title);

    setDeviceType(
      selectedCase.device_type,
    );

    setSymptoms(
      selectedCase.symptoms.join(";"),
    );

    const evidenceEntries =
      Object.entries(
        selectedCase.evidence,
      );

    if (evidenceEntries.length === 0) {
      setObservation("");
      setValue("");
      setSource("CLI");
      setCategory("Network");
    } else {
      const [
        evidenceKey,
        evidenceValue,
      ] = evidenceEntries[0];

      setObservation(evidenceKey);
      setValue(evidenceValue);

      /*
       * Determine evidence source.
       */

      const lowerKey =
        evidenceKey.toLowerCase();

      if (
        lowerKey.includes("utilization") ||
        lowerKey.includes("cpu") ||
        lowerKey.includes("memory") ||
        lowerKey.includes("snmp")
      ) {
        setSource("SNMP");
      } else if (
        lowerKey.includes("packet loss") ||
        lowerKey.includes("latency") ||
        lowerKey.includes("reachability")
      ) {
        setSource("Ping");
      } else if (
        lowerKey.includes("syslog")
      ) {
        setSource("Syslog");
      } else {
        setSource("CLI");
      }

      /*
       * Determine evidence category.
       */

      if (
        lowerKey.includes("interface") ||
        lowerKey.includes("link") ||
        lowerKey.includes("trunk")
      ) {
        setCategory("Interface");
      } else if (
        lowerKey.includes("route") ||
        lowerKey.includes("routing") ||
        lowerKey.includes("ospf") ||
        lowerKey.includes("bgp") ||
        lowerKey.includes("next-hop") ||
        lowerKey.includes("next hop")
      ) {
        setCategory("Routing");
      } else if (
        lowerKey.includes("dns")
      ) {
        setCategory("DNS");
      } else if (
        lowerKey.includes("dhcp")
      ) {
        setCategory("DHCP");
      } else if (
        lowerKey.includes("vlan") ||
        lowerKey.includes("stp") ||
        lowerKey.includes("arp")
      ) {
        setCategory("Layer 2");
      } else if (
        lowerKey.includes("acl") ||
        lowerKey.includes("nat") ||
        lowerKey.includes("mtu") ||
        lowerKey.includes("subnet") ||
        lowerKey.includes("gateway") ||
        lowerKey.includes("ip")
      ) {
        setCategory("Network");
      } else if (
        lowerKey.includes("ntp") ||
        lowerKey.includes("snmp") ||
        lowerKey.includes("syslog") ||
        lowerKey.includes("authentication")
      ) {
        setCategory("Management");
      } else if (
        lowerKey.includes("channel") ||
        lowerKey.includes("rf")
      ) {
        setCategory("Wireless");
      } else {
        setCategory("Network");
      }
    }

    /*
     * Selecting a new case clears the currently
     * displayed diagnosis/review temporarily.
     *
     * The persistence loader below will then
     * restore any saved diagnosis/review.
     */

    setDiagnosis(null);
    setReview(null);
    setReviewNotes("");
    setReviewError("");
    setError("");
  }, [caseId, cases]);

  /*
   * =========================================================
   * RESTORE PERSISTED DIAGNOSIS + REVIEW
   * =========================================================
   *
   * This is the important persistence fix.
   *
   * On refresh:
   *
   *   case
   *     â†“
   *   GET latest diagnoses
   *     â†“
   *   diagnosis_id
   *     â†“
   *   GET saved review
   *     â†“
   *   restore UI
   */

  useEffect(() => {
    if (
      !caseId ||
      cases.length === 0
    ) {
      return;
    }

    let cancelled = false;

    async function loadPersistedDiagnosis() {
      try {
        const diagnosisResponse =
          await fetch(
            `${API_BASE_URL}/api/v1/diagnose/case/${encodeURIComponent(
              caseId,
            )}`,
          );

        if (!diagnosisResponse.ok) {
          return;
        }

        const diagnoses: Diagnosis[] =
          await diagnosisResponse.json();

        if (cancelled) {
          return;
        }

        if (
          !Array.isArray(diagnoses) ||
          diagnoses.length === 0
        ) {
          setDiagnosis(null);
          setReview(null);
          return;
        }

        /*
         * Backend returns diagnoses ordered
         * newest first.
         */

        const latestDiagnosis =
          diagnoses[0];

        setDiagnosis(
          latestDiagnosis,
        );

        /*
         * No database ID means there is no
         * review endpoint we can call.
         */

        if (
          latestDiagnosis.diagnosis_id ===
            null ||
          latestDiagnosis.diagnosis_id ===
            undefined
        ) {
          setReview(null);
          return;
        }

        try {
          const reviewResponse =
            await fetch(
              `${API_BASE_URL}/api/v1/diagnose/${latestDiagnosis.diagnosis_id}/review`,
            );

          if (cancelled) {
            return;
          }

          /*
           * 404 means the diagnosis simply has
           * not been reviewed yet.
           */

          if (
            reviewResponse.status === 404
          ) {
            setReview(null);
            return;
          }

          if (!reviewResponse.ok) {
            throw new Error(
              "Unable to load the saved human review.",
            );
          }

          const savedReview: Review =
            await reviewResponse.json();

          if (!cancelled) {
            setReview(savedReview);
          }
        } catch {
          if (!cancelled) {
            setReview(null);
          }
        }
      } catch {
        if (!cancelled) {
          setDiagnosis(null);
          setReview(null);
        }
      }
    }

    void loadPersistedDiagnosis();

    return () => {
      cancelled = true;
    };
  }, [caseId, cases]);

  /*
   * =========================================================
   * SELECTED CASE
   * =========================================================
   */

  const selectedCase = useMemo(
    () =>
      cases.find(
        (item) =>
          item.case_id === caseId,
      ) ?? null,
    [cases, caseId],
  );

  /*
   * =========================================================
   * EVIDENCE
   * =========================================================
   */

  const evidence: Evidence[] =
    useMemo(
      () => [
        {
          source,
          category,
          observation,
          value,
        },
      ],
      [
        source,
        category,
        observation,
        value,
      ],
    );

  /*
   * =========================================================
   * INPUT HANDLERS
   * =========================================================
   */

  function handleCaseChange(
    event: ChangeEvent<HTMLSelectElement>,
  ) {
    setCaseId(
      event.target.value,
    );
  }

  function handleSourceChange(
    event: ChangeEvent<HTMLSelectElement>,
  ) {
    setSource(
      event.target.value,
    );
  }

  function handleCategoryChange(
    event: ChangeEvent<HTMLInputElement>,
  ) {
    setCategory(
      event.target.value,
    );
  }

  function handleObservationChange(
    event: ChangeEvent<HTMLInputElement>,
  ) {
    setObservation(
      event.target.value,
    );
  }

  function handleValueChange(
    event: ChangeEvent<HTMLInputElement>,
  ) {
    setValue(
      event.target.value,
    );
  }

  /*
   * =========================================================
   * RUN DIAGNOSIS
   * =========================================================
   */

  async function handleDiagnose(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    setLoading(true);
    setError("");
    setDiagnosis(null);
    setReview(null);
    setReviewNotes("");
    setReviewError("");

    try {
      const response =
        await fetch(
          `${API_BASE_URL}/api/v1/diagnose`,
          {
            method: "POST",
            headers: {
              "Content-Type":
                "application/json",
            },
            body: JSON.stringify({
              case_id: caseId,
              title,
              device_type:
                deviceType,
              symptoms: symptoms
                .split(";")
                .map(
                  (item) =>
                    item.trim(),
                )
                .filter(Boolean),
              evidence,
            }),
          },
        );

      const data =
        await response.json();

      if (!response.ok) {
        throw new Error(
          data?.detail ||
            "NetSage could not complete the diagnosis.",
        );
      }

      setDiagnosis(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to connect to the NetSage API.",
      );
    } finally {
      setLoading(false);
    }
  }

  /*
   * =========================================================
   * HUMAN REVIEW
   * =========================================================
   */

  async function handleReview(
    approved: boolean,
  ) {
    if (
      !diagnosis ||
      diagnosis.diagnosis_id ===
        null ||
      diagnosis.diagnosis_id ===
        undefined
    ) {
      setReviewError(
        "The diagnosis ID is unavailable. Please run the diagnosis again.",
      );
      return;
    }

    setReviewLoading(true);
    setReviewError("");

    try {
      const response =
        await fetch(
          `${API_BASE_URL}/api/v1/diagnose/${diagnosis.diagnosis_id}/review`,
          {
            method: "POST",
            headers: {
              "Content-Type":
                "application/json",
            },
            body: JSON.stringify({
              approved,
              notes:
                reviewNotes.trim() ||
                null,
            }),
          },
        );

      const data =
        await response.json();

      if (!response.ok) {
        throw new Error(
          data?.detail ||
            "Unable to save the review.",
        );
      }

      setReview(data);
    } catch (err) {
      setReviewError(
        err instanceof Error
          ? err.message
          : "Unable to save the review.",
      );
    } finally {
      setReviewLoading(false);
    }
  }

  /*
   * =========================================================
   * RENDER
   * =========================================================
   */

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">
            N
          </div>

          <div>
            <div className="brand-name">
              NetSage AI
            </div>

            <div className="brand-subtitle">
              Network Intelligence Platform
            </div>
          </div>
        </div>

        <div className="system-status">
          <span className="status-dot" />

          <span>
            Diagnostic Engine Ready
          </span>
        </div>
      </header>

      <main className="workspace">
        <section className="hero">
          <div>
            <div className="eyebrow">
              AI-ASSISTED TROUBLESHOOTING
            </div>

            <h1>
              Diagnose network incidents
              <br />
              with evidence-driven
              intelligence.
            </h1>

            <p>
              Combine deterministic
              network checks with AI
              reasoning to identify
              probable root causes,
              supporting evidence, and
              recommended remediation
              actions.
            </p>
          </div>

          <div className="hero-badge">
            <span>
              {cases.length}
            </span>

            <small>
              diagnostic cases
            </small>
          </div>
        </section>

        {cases.length > 0 && (
          <section className="results-section dashboard-analytics">
            <div className="results-heading">
              <div>
                <div className="panel-kicker">
                  OPERATIONS DASHBOARD
                </div>
                <h2>
                  Network diagnostic overview
                </h2>
              </div>

              <div className="confidence">
                <span>
                  Dataset
                </span>
                <strong>
                  {cases.length} cases
                </strong>
              </div>
            </div>

            <div className="result-grid">
              <div className="result-card">
                <span className="result-label">
                  ISSUE TYPES
                </span>
                <h3>
                  {new Set(
                    cases
                      .map((item) => item.concept)
                      .filter(Boolean),
                  ).size}
                </h3>
                <p>
                  Distinct diagnostic concepts represented in the case library.
                </p>
              </div>

              <div className="result-card">
                <span className="result-label">
                  HIGH / CRITICAL
                </span>
                <h3>
                  {
                    cases.filter(
                      (item) =>
                        item.severity?.toLowerCase() === "high" ||
                        item.severity?.toLowerCase() === "critical",
                    ).length
                  }
                </h3>
                <p>
                  Cases requiring elevated troubleshooting attention.
                </p>
              </div>

              <div className="result-card">
                <span className="result-label">
                  RESPONSIBLE AI CORRECTIONS
                </span>
                <h3>5</h3>
                <p>
                  Documented human corrections retained for Responsible AI evaluation.
                </p>
              </div>

              <div className="result-card">
                <span className="result-label">
                  AI / HUMAN AGREEMENT
                </span>
                <h3>40%</h3>
                <p>
                  2 of 5 documented reviews matched the AI diagnosis.
                </p>
              </div>
            </div>

            <div className="result-grid">
              <div className="result-card">
                <span className="result-label">
                  ISSUE-TYPE DISTRIBUTION
                </span>
                <ul>
                  {Array.from(
                    cases.reduce(
                      (counts, item) => {
                        const key = item.concept || "Unclassified";
                        counts.set(key, (counts.get(key) || 0) + 1);
                        return counts;
                      },
                      new Map<string, number>(),
                    ),
                  )
                    .sort((a, b) => b[1] - a[1])
                    .map(([concept, count]) => (
                      <li key={concept}>
                        <strong>{concept}</strong>: {count}
                      </li>
                    ))}
                </ul>
              </div>

              <div className="result-card">
                <span className="result-label">
                  SEVERITY DISTRIBUTION
                </span>
                <ul>
                  {Array.from(
                    cases.reduce(
                      (counts, item) => {
                        const key = item.severity || "Unclassified";
                        counts.set(key, (counts.get(key) || 0) + 1);
                        return counts;
                      },
                      new Map<string, number>(),
                    ),
                  )
                    .sort((a, b) => b[1] - a[1])
                    .map(([severity, count]) => (
                      <li key={severity}>
                        <strong>{severity}</strong>: {count}
                      </li>
                    ))}
                </ul>
              </div>
            </div>
          </section>
        )}

        <div className="content-grid">
          <section className="panel diagnosis-panel">
            <div className="panel-header">
              <div>
                <div className="panel-kicker">
                  DIAGNOSIS REQUEST
                </div>

                <h2>
                  Incident details
                </h2>
              </div>

              <span className="panel-number">
                01
              </span>
            </div>

            {casesLoading ? (
              <div className="loading-state">
                Loading diagnostic
                case library...
              </div>
            ) : casesError ? (
              <div className="error-box">
                <strong>
                  Case library unavailable
                </strong>

                <span>
                  {casesError}
                </span>
              </div>
            ) : (
              <form
                onSubmit={
                  handleDiagnose
                }
              >
                <label>
                  <span>
                    Diagnostic case
                  </span>

                  <select
                    value={caseId}
                    onChange={
                      handleCaseChange
                    }
                    required
                  >
                    {cases.map(
                      (item) => (
                        <option
                          key={
                            item.case_id
                          }
                          value={
                            item.case_id
                          }
                        >
                          {item.case_id}{" "}
                          -{" "}
                          {item.title}
                        </option>
                      ),
                    )}
                  </select>
                </label>

                <div className="selected-case-meta">
                  {selectedCase?.osi_layer && (
                    <span>
                      {
                        selectedCase.osi_layer
                      }
                    </span>
                  )}

                  {selectedCase?.concept && (
                    <span>
                      {
                        selectedCase.concept
                      }
                    </span>
                  )}

                  {selectedCase?.severity && (
                    <span>
                      Severity:{" "}
                      {
                        selectedCase.severity
                      }
                    </span>
                  )}
                </div>

                {(selectedCase?.topology_note || selectedCase?.show_output) && (
                  <div className="case-context">
                    {selectedCase?.topology_note && (
                      <div className="case-context-block">
                        <span className="case-context-label">
                          TOPOLOGY CONTEXT
                        </span>
                        <p>{selectedCase.topology_note}</p>
                      </div>
                    )}

                    {selectedCase?.show_output && (
                      <div className="case-context-block">
                        <span className="case-context-label">
                          OBSERVED DEVICE OUTPUT
                        </span>
                        <pre>{selectedCase.show_output}</pre>
                      </div>
                    )}
                  </div>
                )}

                <div className="field-grid">
                  <label>
                    <span>
                      Case ID
                    </span>

                    <input
                      value={caseId}
                      onChange={(
                        event,
                      ) =>
                        setCaseId(
                          event.target
                            .value,
                        )
                      }
                      required
                    />
                  </label>

                  <label>
                    <span>
                      Device type
                    </span>

                    <select
                      value={
                        deviceType
                      }
                      onChange={(
                        event,
                      ) =>
                        setDeviceType(
                          event.target
                            .value,
                        )
                      }
                    >
                      <option value="router">
                        Router
                      </option>

                      <option value="switch">
                        Switch
                      </option>

                      <option value="firewall">
                        Firewall
                      </option>

                      <option value="server">
                        Server
                      </option>

                      <option value="access-point">
                        Access Point
                      </option>

                      <option value="wireless-controller">
                        Wireless Controller
                      </option>
                    </select>
                  </label>
                </div>

                <label>
                  <span>
                    Incident title
                  </span>

                  <input
                    value={title}
                    onChange={(
                      event,
                    ) =>
                      setTitle(
                        event.target
                          .value,
                      )
                    }
                    required
                  />
                </label>

                <label>
                  <span>
                    Symptoms
                  </span>

                  <textarea
                    value={symptoms}
                    onChange={(
                      event,
                    ) =>
                      setSymptoms(
                        event.target
                          .value,
                      )
                    }
                    rows={3}
                    required
                  />
                </label>

                <div className="section-divider">
                  <span>
                    Evidence
                  </span>
                </div>

                <div className="field-grid">
                  <label>
                    <span>
                      Source
                    </span>

                    <select
                      value={source}
                      onChange={
                        handleSourceChange
                      }
                    >
                      <option>
                        SNMP
                      </option>

                      <option>
                        CLI
                      </option>

                      <option>
                        Ping
                      </option>

                      <option>
                        Syslog
                      </option>

                      <option>
                        Telemetry
                      </option>

                      <option>
                        Manual
                      </option>
                    </select>
                  </label>

                  <label>
                    <span>
                      Category
                    </span>

                    <input
                      value={category}
                      onChange={
                        handleCategoryChange
                      }
                      required
                    />
                  </label>
                </div>

                <div className="field-grid">
                  <label>
                    <span>
                      Observation
                    </span>

                    <input
                      value={
                        observation
                      }
                      onChange={
                        handleObservationChange
                      }
                      required
                    />
                  </label>

                  <label>
                    <span>
                      Value
                    </span>

                    <input
                      value={value}
                      onChange={
                        handleValueChange
                      }
                    />
                  </label>
                </div>

                {error && (
                  <div className="error-box">
                    <strong>
                      Diagnosis unavailable
                    </strong>

                    <span>
                      {error}
                    </span>
                  </div>
                )}

                <button
                  className="diagnose-button"
                  type="submit"
                  disabled={loading}
                >
                  {loading ? (
                    <>
                      <span className="spinner" />

                      Analyzing
                      evidence...
                    </>
                  ) : (
                    <>
                      Run diagnosis

                      <span>
                        {"->"}
                      </span>
                    </>
                  )}
                </button>
              </form>
            )}
          </section>

          <aside className="panel examples-panel">
            <div className="panel-header">
              <div>
                <div className="panel-kicker">
                  CASE LIBRARY
                </div>

                <h2>
                  Network incidents
                </h2>
              </div>

              <span className="panel-number">
                02
              </span>
            </div>

            <p className="panel-description">
              Select a representative
              incident from the backend
              case library. Cases are
              loaded directly from the
              diagnostic dataset.
            </p>

            <div className="example-list">
              {cases
                .slice(0, 8)
                .map((item) => (
                  <button
                    className="example-card"
                    key={
                      item.case_id
                    }
                    type="button"
                    onClick={() =>
                      setCaseId(
                        item.case_id,
                      )
                    }
                  >
                    <div className="example-topline">
                      <span>
                        {
                          item.case_id
                        }
                      </span>

                      <span>
                        {
                          item.device_type
                        }
                      </span>
                    </div>

                    <strong>
                      {item.title}
                    </strong>

                    <small>
                      {Object.entries(
                        item.evidence,
                      )
                        .map(
                          ([
                            key,
                            itemValue,
                          ]) =>
                            `${key}: ${itemValue}`,
                        )
                        .join(" . ")}
                    </small>
                  </button>
                ))}
            </div>

            {cases.length > 8 && (
              <div className="case-library-count">
                +{" "}
                {cases.length - 8}{" "}
                additional cases
                available in the
                selector
              </div>
            )}
          </aside>
        </div>

        {diagnosis && (
          <section className="results-section">
            <div className="results-heading">
              <div>
                <div className="panel-kicker">
                  DIAGNOSTIC RESULT
                </div>

                <h2>
                  Investigation summary
                </h2>
              </div>

              <div className="confidence">
                <span>
                  Confidence
                </span>

                <strong>
                  {Math.round(
                    diagnosis.confidence *
                      100,
                  )}
                  %
                </strong>
              </div>
            </div>

            <div className="result-grid">
              <div className="result-card root-cause-card">
                <span className="result-label">
                  PROBABLE ROOT CAUSE
                </span>

                <h3>
                  {
                    diagnosis.root_cause
                  }
                </h3>

                <span className="case-reference">
                  {
                    diagnosis.case_id
                  }
                </span>
              </div>

              <div className="result-card">
                <span className="result-label">
                  SUPPORTING EVIDENCE
                </span>

                <ul>
                  {diagnosis.supporting_evidence.map(
                    (
                      item,
                      index,
                    ) => (
                      <li
                        key={`${item}-${index}`}
                      >
                        {item}
                      </li>
                    ),
                  )}
                </ul>
              </div>

              <div className="result-card">
                <span className="result-label">
                  RECOMMENDED ACTIONS
                </span>

                <ol>
                  {diagnosis.recommended_actions.map(
                    (
                      item,
                      index,
                    ) => (
                      <li
                        key={`${item}-${index}`}
                      >
                        {item}
                      </li>
                    ),
                  )}
                </ol>
              </div>

              <div className="result-card">
                <span className="result-label">
                  UNCERTAINTY
                </span>

                <ul>
                  {diagnosis.uncertainty.map(
                    (
                      item,
                      index,
                    ) => (
                      <li
                        key={`${item}-${index}`}
                      >
                        {item}
                      </li>
                    ),
                  )}
                </ul>

                {diagnosis.requires_human_review &&
                  !review && (
                    <div className="review-badge">
                      Human review
                      required
                    </div>
                  )}
              </div>
            </div>

            {diagnosis.requires_human_review && (
              <div className="review-panel">
                <div className="review-header">
                  <div>
                    <div className="panel-kicker">
                      HUMAN REVIEW
                    </div>

                    <h3>
                      Validate this
                      diagnosis
                    </h3>

                    <p>
                      Confirm whether
                      the proposed
                      root cause and
                      remediation are
                      appropriate
                      based on the
                      available
                      evidence.
                    </p>
                  </div>

                  {review && (
                    <div
                      className={
                        review.approved
                          ? "review-status approved"
                          : "review-status rejected"
                      }
                    >
                      {review.approved
                        ? "Approved"
                        : "Rejected"}
                    </div>
                  )}
                </div>

                {review ? (
                  <div className="review-complete">
                    <div>
                      <strong>
                        Diagnosis{" "}
                        {review.approved
                          ? "approved"
                          : "rejected"}
                      </strong>

                      <span>
                        Reviewed{" "}
                        {new Date(
                          review.reviewed_at,
                        ).toLocaleString()}
                      </span>
                    </div>

                    {review.notes && (
                      <div className="review-notes-display">
                        <span>
                          Reviewer
                          notes
                        </span>

                        <p>
                          {
                            review.notes
                          }
                        </p>
                      </div>
                    )}
                  </div>
                ) : (
                  <>
                    <label>
                      <span>
                        Review notes{" "}
                        <small>
                          Optional
                        </small>
                      </span>

                      <textarea
                        value={
                          reviewNotes
                        }
                        onChange={(
                          event,
                        ) =>
                          setReviewNotes(
                            event.target
                              .value,
                          )
                        }
                        rows={4}
                        maxLength={2000}
                        placeholder="Add validation notes, observations, or reasons for rejection..."
                      />
                    </label>

                    {reviewError && (
                      <div className="error-box">
                        <strong>
                          Review
                          unavailable
                        </strong>

                        <span>
                          {
                            reviewError
                          }
                        </span>
                      </div>
                    )}

                    <div className="review-actions">
                      <button
                        type="button"
                        className="review-button reject"
                        disabled={
                          reviewLoading
                        }
                        onClick={() =>
                          void handleReview(
                            false,
                          )
                        }
                      >
                        {reviewLoading
                          ? "Saving..."
                          : "Reject diagnosis"}
                      </button>

                      <button
                        type="button"
                        className="review-button approve"
                        disabled={
                          reviewLoading
                        }
                        onClick={() =>
                          void handleReview(
                            true,
                          )
                        }
                      >
                        {reviewLoading
                          ? "Saving..."
                          : "Approve diagnosis"}
                      </button>
                    </div>
                  </>
                )}
              </div>
            )}
          </section>
        )}
      </main>

      <footer>
        <span>
          NetSage AI
        </span>

        <span>
          Evidence-driven network
          troubleshooting
        </span>
      </footer>
    </div>
  );
}

export default App;


