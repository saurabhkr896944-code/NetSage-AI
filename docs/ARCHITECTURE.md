# NetSage AI — System Architecture

## 1. Purpose

NetSage AI is an evidence-driven AI-assisted network troubleshooting and diagnosis platform.

The architecture combines:

- Structured troubleshooting cases
- Network evidence ingestion
- Deterministic troubleshooting rules
- AI-assisted reasoning
- Structured LLM response validation
- Diagnosis grounding
- Deterministic fallback
- Persistent diagnosis records
- Human review

The system is designed as a decision-support platform for network engineers rather than an autonomous network-control system.

---

# 2. High-Level Architecture

```text
                         +----------------------+
                         |   Network Engineer   |
                         +----------+-----------+
                                    |
                                    v
                         +----------------------+
                         |   React Dashboard    |
                         |   TypeScript / Vite  |
                         +----------+-----------+
                                    |
                              HTTP / JSON
                                    |
                                    v
                         +----------------------+
                         |      FastAPI API     |
                         +----------+-----------+
                                    |
                 +------------------+------------------+
                 |                                     |
                 v                                     v
        +-------------------+                 +-------------------+
        |   Case Services   |                 | Diagnosis Services|
        +---------+---------+                 +---------+---------+
                  |                                     |
                  v                                     v
        +-------------------+                 +-------------------+
        | Evidence / Case   |                 | Orchestrator      |
        | Analysis          |                 +---------+---------+
        +---------+---------+                           |
                  |                         +-----------+-----------+
                  v                         |                       |
        +-------------------+               v                       v
        | Deterministic     |      +-------------------+   +----------------+
        | Rule Engine       |      | AI Diagnosis      |   | Deterministic  |
        +---------+---------+      | Pipeline          |   | Fallback       |
                  |                +---------+---------+   +--------+-------+
                  |                          |                      |
                  +--------------------------+----------------------+
                                             |
                                             v
                                  +----------------------+
                                  | Diagnosis Validation |
                                  +----------+-----------+
                                             |
                                             v
                                  +----------------------+
                                  | Grounding Validation |
                                  +----------+-----------+
                                             |
                                             v
                                  +----------------------+
                                  | Diagnosis Repository  |
                                  +----------+-----------+
                                             |
                                             v
                                  +----------------------+
                                  |   SQLite Database     |
                                  +----------+-----------+
                                             |
                                             v
                                  +----------------------+
                                  |    Human Review       |
                                  +----------------------+