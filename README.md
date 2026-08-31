NetSage AI

Evidence-driven AI-assisted network troubleshooting and diagnosis platform.

NetSage AI combines deterministic network rules, structured network evidence, AI-assisted reasoning, diagnosis grounding, persistent diagnosis records, and human review to help network engineers investigate network incidents.

Project Status

Stable portfolio-ready prototype

Current verified capabilities:

33 structured troubleshooting cases

Deterministic rule-based diagnosis

AI-assisted diagnosis through an OpenAI provider

Structured LLM response validation

Evidence-grounding validation

Deterministic fallback when the LLM provider is unavailable

SQLite persistence

Alembic database migrations

Human review workflow

React + TypeScript diagnostic dashboard

FastAPI REST API

104 automated backend tests

Verified production frontend build

Verified browser-based diagnosis workflow

Product Overview

NetSage AI is designed to assist network engineers in troubleshooting network incidents through an evidence-driven workflow.

The platform combines:

Structured troubleshooting cases

Network evidence ingestion

Deterministic troubleshooting rules

AI-assisted reasoning

Diagnosis grounding

Persistent diagnosis records

Human review

A professional web dashboard

The system is designed as an AI-assisted decision-support platform, not an autonomous network-control system.

AI reasoning operates on supplied case information, observed evidence, and deterministic findings rather than inventing network conditions.

Screenshots


Dashboard Overview

### Dashboard Overview

![NetSage AI Dashboard](docs/screenshots/01-dashboard-overview.png)

### Incident & Evidence

![Incident and Evidence](docs/screenshots/02-incident-evidence.png)

### Diagnosis Result

![Diagnosis Result](docs/screenshots/03-diagnosis-result.png)

### Human Review

![Human Review](docs/screenshots/04-human-review.png)

### API Documentation

![API Documentation](docs/screenshots/05-api-documentation.png)

Incident & Evidence



Diagnosis Result



Human Review



API Documentation



Diagnostic Workflow

Network Case
     |
     v
Structured Evidence
     |
     v
Evidence Ingestion
     |
     v
Deterministic Rule Engine
     |
     +-------------------+
     |                   |
     v                   v
Rule Findings       LLM Reasoning
     |                   |
     +---------+---------+
               |
               v
      Diagnosis Validation
               |
               v
       Grounding Validation
               |
               v
        Grounded Diagnosis
               |
               v
       Database Persistence
               |
               v
          Human Review

Core Features

1. Structured Troubleshooting Cases

The platform maintains a curated diagnostic case library containing network incidents, symptoms, evidence, expected root causes, and associated troubleshooting rules.

The current dataset contains 33 structured troubleshooting cases.

2. Deterministic Rule Engine

Network conditions are evaluated using explicit troubleshooting rules.

Current rule coverage includes:

Interface utilization

Interface input errors

Interface output drops

Link flapping

VLAN configuration

Trunk status

STP conditions

ARP resolution

Routing problems

Missing routes

Default routes

Next-hop conditions

Routing loops

Gateway mismatches

MTU mismatches

NAT translation

ACL blocking

DNS resolution

DHCP

NTP synchronization

SNMP monitoring

Syslog delivery

Wireless authentication

Wireless channel conditions

Duplicate IP conditions

Incorrect subnet masks

3. AI-Assisted Diagnosis

Deterministic findings and supplied evidence can be passed to an LLM provider for structured diagnostic reasoning.

The AI diagnosis workflow is designed to:

Use only supplied information

Avoid inventing evidence

Distinguish observed facts from inferred conclusions

State uncertainty

Recommend evidence-relevant troubleshooting actions

Require human review when appropriate

4. Structured LLM Output

LLM responses are validated against the application's structured Diagnosis schema before being accepted by the diagnosis workflow.

Example:

{
  "case_id": "CASE-001",
  "root_cause": "Interface utilization exceeds the high-utilization threshold.",
  "supporting_evidence": [
    "Interface utilization: 96.0%"
  ],
  "confidence": 0.8,
  "recommended_actions": [
    "Investigate traffic source."
  ],
  "uncertainty": [
    "Further validation is recommended."
  ],
  "requires_human_review": true
}

5. Diagnosis Grounding

NetSage AI validates whether supporting evidence returned by the AI can be traced back to supplied evidence or deterministic rule findings.

Unsupported diagnostic evidence is rejected.

6. Deterministic Fallback

If the LLM provider fails, NetSage AI can fall back to deterministic diagnosis generation.

This allows the core diagnostic workflow to remain functional when an external AI service is unavailable.

7. Persistent Diagnosis Records

Diagnosis results are persisted using SQLAlchemy and SQLite.

Stored information includes:

Case ID

Root cause

Supporting evidence

Confidence

Recommended actions

Uncertainty

Human-review requirement

Creation timestamp

8. Human Review

Diagnoses support an explicit human review workflow.

Review records contain:

Diagnosis ID

Approval status

Reviewer notes

Review timestamp

The system supports both approval and rejection of diagnostic conclusions.

Architecture

The detailed system architecture is documented separately:

View System Architecture

High-level architecture:

+------------------------------------------------+
|                React Dashboard                 |
|               TypeScript / Vite                |
+-------------------------+----------------------+
                          |
                          | HTTP / JSON
                          v
+------------------------------------------------+
|                    FastAPI                     |
|                   REST API                     |
+-------------------------+----------------------+
                          |
                          v
+------------------------------------------------+
|              Application Services              |
+------------------------------------------------+
| Case Loader                                    |
| Evidence Ingestion                             |
| Case Analyzer                                  |
| Rule Catalog                                   |
| Diagnosis Orchestrator                         |
+-------------------------+----------------------+
                          |
             +------------+------------+
             |                         |
             v                         v
+-------------------------+  +-------------------+
|      Rule Engine        |  |   AI Diagnosis    |
|                         |  |                   |
| Deterministic Rules     |  | OpenAI Provider   |
|                         |  | Prompt Builder    |
|                         |  | Response Parser   |
+------------+------------+  +---------+---------+
             |                         |
             +------------+------------+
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
               | Diagnosis Repository |
               +----------+-----------+
                          |
                          v
               +----------------------+
               | SQLite Database      |
               +----------------------+
                          |
                          v
               +----------------------+
               | Human Review         |
               +----------------------+

Technology Stack

Backend

Python 3.12

FastAPI

Pydantic

SQLAlchemy

Alembic

SQLite

OpenAI API

Frontend

React

TypeScript

Vite

CSS

Testing

pytest

FastAPI test client

SQLAlchemy test sessions

Mocked LLM providers

Development

Git

PowerShell

Python virtual environment

npm

API

Health Check

GET /health

Example response:

{
  "status": "healthy"
}

List Troubleshooting Cases

GET /api/v1/cases

Returns the structured troubleshooting case library.

Create Diagnosis

POST /api/v1/diagnose

Example request:

{
  "case_id": "CASE-001",
  "evidence": [
    {
      "source": "SNMP",
      "category": "Interface",
      "observation": "Interface utilization",
      "value": "96%"
    }
  ]
}

Retrieve Case Diagnoses

GET /api/v1/diagnose/case/{case_id}

Retrieve Diagnosis

GET /api/v1/diagnose/{diagnosis_id}

Create Human Review

POST /api/v1/diagnose/{diagnosis_id}/review

Example:

{
  "approved": true,
  "notes": "Root cause confirmed."
}

Retrieve Human Review

GET /api/v1/diagnose/{diagnosis_id}/review

Interactive API documentation is available through FastAPI Swagger UI at:

http://127.0.0.1:8000/docs

Repository Structure

NetSage-AI/
|
+-- backend/
|   +-- app/
|       +-- api/
|       +-- core/
|       +-- db/
|       +-- middleware/
|       +-- repositories/
|       +-- schemas/
|       +-- services/
|           +-- ai/
|           +-- rules/
|   +-- tests/
|
+-- alembic/
|   +-- versions/
|
+-- data/
|   +-- cases/
|       +-- cases.csv
|
+-- docs/
|   +-- ARCHITECTURE.md
|   +-- screenshots/
|
+-- frontend/
+-- models/
+-- outputs/
+-- prompts/
+-- scripts/
+-- tests/
|
+-- .env.example
+-- .gitignore
+-- alembic.ini
+-- pyproject.toml
+-- requirements.txt
+-- README.md

Local Development

Prerequisites

Install:

Python 3.12

Node.js / npm

Git

Docker is not required for the current local development workflow.

Backend Setup

From the repository root:

.\.venv\Scripts\Activate.ps1

Start the FastAPI backend:

uvicorn app.main:app --app-dir backend --reload

Backend:

http://127.0.0.1:8000

FastAPI Swagger documentation:

http://127.0.0.1:8000/docs

ReDoc:

http://127.0.0.1:8000/redoc

Frontend Setup

Open a separate terminal.

cd frontend
npm install
npm run dev

Vite will display the local development URL.

The frontend communicates with the FastAPI backend.

Development Workflow

Use separate terminals for the backend and frontend.

Terminal 1 — Backend

cd C:\Users\KIIT0001\OneDrive\Documents\NetSage-AI
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --app-dir backend --reload

Terminal 2 — Frontend

cd C:\Users\KIIT0001\OneDrive\Documents\NetSage-AI\frontend
npm run dev

Terminal 3 — Development Commands

Use this terminal for:

pytest
alembic current
alembic upgrade head
git status
git diff

Database

NetSage AI currently uses SQLite for local persistence.

Database configuration:

sqlite:///./data/netsage.db

Alembic manages database schema migrations.

Check Current Migration

alembic current

Check Migration Heads

alembic heads

Apply Migrations

alembic upgrade head

Current verified migration:

f4b1a7dbce02 (head)

Environment Configuration

Create a local .env file based on .env.example.

Example:

APP_NAME=NetSage AI
APP_ENV=development
APP_VERSION=0.1.0

API_HOST=127.0.0.1
API_PORT=8000

DATABASE_URL=sqlite:///./data/netsage.db

AI_PROVIDER=openai
OPENAI_API_KEY=
OPENAI_MODEL=gpt-5-mini

LOG_LEVEL=INFO

Never commit .env.

Environment files and local database files are excluded through .gitignore.

Testing

Run the complete backend test suite from the repository root:

python -m pytest -q

Current verified result:

104 passed

The test suite covers:

Case loading

Dataset validation

Case schema validation

Case-to-rule mapping

Deterministic rule execution

Rule catalog behavior

Evidence ingestion

Evidence schema validation

Diagnosis generation

Diagnosis orchestration

LLM provider behavior

OpenAI provider failures

Structured response parsing

Diagnosis grounding

API behavior

Database persistence

Diagnosis repositories

Human review repositories

Health endpoint

Error handling

Frontend Production Build

From the frontend directory:

npm run build

Current verified result:

✓ built

Responsible AI Design

NetSage AI is designed as an AI-assisted troubleshooting system, rather than an autonomous network-control system.

Evidence Grounding

AI-generated supporting evidence is checked against supplied evidence and deterministic findings.

Explainability

Diagnoses contain supporting evidence and recommended actions.

Uncertainty

The diagnosis schema explicitly represents uncertainty.

Human Oversight

The system supports human approval and rejection of diagnostic conclusions.

Deterministic Safeguards

Deterministic rules provide an independent diagnostic layer and fallback when AI services are unavailable.

Structured Outputs

AI responses must conform to the application's diagnosis schema before entering the diagnosis workflow.

Security Considerations

Current safeguards include:

API credentials loaded from environment configuration

.env excluded from Git

Local database files excluded from Git

Structured validation of external AI responses

Controlled provider error handling

Explicit human-review state

For production deployment, additional security controls should be introduced, including:

Authentication

Authorization / RBAC

Rate limiting

Secret-management infrastructure

Hardened CORS configuration

HTTPS

Production database security

Audit logging

Monitoring and alerting

Current Validation

The following checks have been successfully verified:

GET /health
    -> 200 OK

GET /api/v1/cases
    -> 200 OK

POST /api/v1/diagnose
    -> 200 OK

POST /api/v1/diagnose/{id}/review
    -> 201 Created

Backend automated tests
    -> 104 passed

Frontend production build
    -> passed

Alembic migration
    -> f4b1a7dbce02 (head)

Git repository
    -> clean

The browser workflow has also been verified:

Select Case
      |
      v
Evidence populated
      |
      v
Run Diagnosis
      |
      v
Diagnostic Result
      |
      v
Supporting Evidence
      |
      v
Recommended Actions
      |
      v
Human Review

Limitations

NetSage AI is currently a portfolio-ready prototype.

The current implementation uses a curated troubleshooting dataset rather than live enterprise network telemetry.

Network evidence is supplied through structured input rather than direct production-device collection.

The diagnostic output is intended to assist qualified network engineers and should not be treated as an autonomous replacement for professional network operations.

Future Development

Potential extensions include:

Live SNMP telemetry ingestion

Syslog ingestion

NetFlow integration

Cisco device integrations

Larger diagnostic datasets

Retrieval-augmented network knowledge

Diagnosis history and analytics

PostgreSQL deployment

Authentication and role-based access control

Enterprise audit logging

Production observability

CI/CD automation

Containerized deployment

Cloud deployment

Project Milestone

Current verified milestone:

659e78c docs: add system architecture

Previous feature milestone:

f922d5a feat: complete evidence-driven diagnosis platform

The current repository contains the tested implementation together with architecture documentation and project screenshots.

License

This project is intended for educational, portfolio, and demonstration purposes.