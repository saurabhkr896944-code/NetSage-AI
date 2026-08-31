# NetSage AI

AI-assisted network troubleshooting and diagnosis platform that combines deterministic network rules, structured network evidence, LLM reasoning, persistent diagnosis records, and human review.

## Project Status

Production-ready prototype / portfolio project.

- 33 troubleshooting cases
- Deterministic rule-based diagnosis
- AI-assisted diagnosis
- Structured LLM output validation
- Deterministic fallback when the LLM is unavailable
- SQLite persistence
- Human review workflow
- Diagnosis and review retrieval
- React + TypeScript dashboard
- FastAPI backend
- 104 automated backend tests passing
- Production frontend build verified

---

## Overview

NetSage AI helps network engineers investigate network incidents using an evidence-driven workflow.

The platform combines:

1. Structured troubleshooting cases
2. Network evidence ingestion
3. Deterministic troubleshooting rules
4. AI-assisted reasoning
5. Grounding validation
6. Persistent diagnosis records
7. Human review and approval
8. A web-based diagnostic dashboard

The system is designed to keep observed evidence separate from inferred conclusions and to require human validation when appropriate.

---

## Key Features

### Evidence-driven diagnosis

Network evidence is represented using structured fields:

- Source
- Category
- Observation
- Value

This provides a consistent interface for diagnostic processing.

### Deterministic rule engine

NetSage AI contains deterministic troubleshooting rules for network conditions such as:

- High interface utilization
- DNS resolution failures
- DHCP failures
- Gateway mismatches
- VLAN configuration issues
- Routing conditions
- Other network troubleshooting scenarios

Each case is associated with an expected rule.

### AI-assisted reasoning

The deterministic findings and supplied evidence are passed to an LLM provider for structured diagnosis.

The AI is instructed to:

- Use only supplied information
- Avoid inventing evidence
- Distinguish facts from conclusions
- State uncertainty
- Provide practical troubleshooting actions
- Require human review when appropriate

### Structured AI responses

LLM responses are validated against the application's `Diagnosis` schema.

A diagnosis contains:

```text
case_id
root_cause
supporting_evidence
confidence
recommended_actions
uncertainty
requires_human_review