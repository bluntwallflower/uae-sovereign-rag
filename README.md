# UAE Sovereign M365 RAG Platform

A production-oriented portfolio project demonstrating an enterprise **Microsoft 365 Retrieval-Augmented Generation (RAG)** platform designed around **UAE data residency (`uaenorth` / `uaecentral`)**, **zero-trust ACL enforcement**, **human-in-the-loop governance**, and **ISO 27001 / UAE PDPL** auditability.

> **Status:** Active build (~30% complete). Backend foundation, PostgreSQL 16 schema, Alembic migrations, and RBAC auth boundary are live. See [LEARNING_TRACKER.md](LEARNING_TRACKER.md) for the step-by-step build log and architecture notes.

---

## Architecture Overview

```mermaid
flowchart LR
    UI["React + TS UI<br/>(Approval & Audit)"] --> API["FastAPI (Async)<br/>X-Request-ID + RBAC"]
    API --> PG["PostgreSQL 16<br/>Tenants, Docs, Audit Logs"]
    API --> Search["Azure AI Search<br/>Hybrid + ACL Filter"]
    API --> AOAI["Azure OpenAI<br/>UAE North + Citations"]
    Graph["Microsoft Graph<br/>(Mock + Real Adapter)"] --> OCR["Document Intelligence<br/>EN/AR OCR"]
    OCR --> PG
    OCR --> Search
```

---

## Key Security & Sovereignty Design Choices

- **UAE Residency Guardrail:** `Settings` in `backend/src/uae_sovereign_rag/config.py` restricts `AZURE_REGION` to `Literal["uaenorth", "uaecentral"]` — non-UAE regions fail fast on startup.
- **Fail-Closed Auth:** `ENVIRONMENT=prod` with `AUTH_MODE=mock` crashes on boot (`ValidationError`). Non-mock auth fails closed with `501` until Entra ID JWT validation is wired.
- **Immutable Request Identity:** `Principal` uses `@dataclass(frozen=True)` and `frozenset` for `roles` and `group_ids` so permissions cannot be mutated mid-request.
- **Data Minimization in Audits:** `audit_logs` stores `prompt_hash` and `response_hash` (SHA-256) plus `cited_doc_ids` and `policy_decision` instead of raw sensitive text.
- **End-to-End Traceability:** HTTP middleware attaches or preserves an `X-Request-ID` header on every request/response for cross-service incident forensics.
- **Idempotent Ingestion Ready:** `documents.content_hash` (SHA-256) lets repeated Graph syncs skip unchanged files and avoid wasted OCR/embedding cost.
- **Offline-First Mock Adapters:** All cloud integrations (`auth`, `graph`, `ocr`, `search`, `llm`) default to `mock` for safe local development without cloud credentials.

---

## Roadmap

- [x] **Phase 0:** Sovereign baseline, `.gitignore`, Python 3.12 (`uv`), fail-fast `pydantic-settings`
- [x] **Phase 1:** Async FastAPI app factory, `X-Request-ID`, `pytest` harness, async SQLAlchemy 2.0, PostgreSQL 16, Alembic migration
- [ ] **Phase 2:** Auth boundary (`auth.py` done), append-only `audit.py`, `/whoami` & RBAC tests
- [ ] **Phase 3:** Microsoft Graph ingestion (mock + real), EN/AR Document Intelligence OCR, bilingual chunking
- [ ] **Phase 4:** Azure AI Search hybrid retrieval, mandatory pre-retrieval ACL trimming, UAE North OpenAI model routing & citations
- [ ] **Phase 5:** React + TypeScript approval workflow, citation viewer, and audit explorer UI
- [ ] **Phase 6:** Automated bilingual evals & prompt-injection / ACL-leakage red-teaming
- [ ] **Phase 7:** Azure UAE North IaC (Bicep / Terraform) with Private Endpoints, Managed Identity & Azure Policy

---

## Local Quickstart

**Prerequisites:** macOS/Linux, [`uv`](https://docs.astral.sh/uv/), PostgreSQL 16.

```bash
# 1. Start PostgreSQL and create database (macOS Homebrew example)
brew install postgresql@16
brew services start postgresql@16
/opt/homebrew/opt/postgresql@16/bin/createdb uae_rag
/opt/homebrew/opt/postgresql@16/bin/psql -d uae_rag -c "CREATE ROLE postgres WITH LOGIN SUPERUSER PASSWORD 'postgres';"

# 2. Install backend dependencies & run migrations
cd backend
uv sync
uv run alembic upgrade head

# 3. Run automated tests
uv run pytest -v

# 4. Start the API server
uv run uvicorn uae_sovereign_rag.main:app --reload --port 8000
```

Verify health endpoint:
```bash
curl -i http://localhost:8000/health
```
Interactive OpenAPI docs: `http://localhost:8000/docs`

---

## Repository Structure

```text
.
├── .env.example                 # Safe configuration blueprint (no secrets)
├── LEARNING_TRACKER.md          # Living architecture log & interview Q&A
├── backend/
│   ├── alembic.ini
│   ├── migrations/              # Async Alembic migrations
│   ├── pyproject.toml           # Dependencies & pytest config
│   ├── uv.lock                  # Deterministic dependency lockfile
│   ├── src/uae_sovereign_rag/
│   │   ├── auth.py              # Immutable Principal + RBAC dependency
│   │   ├── config.py            # Fail-fast typed settings & UAE guardrail
│   │   ├── db.py                # Async SQLAlchemy 2.0 engine & session
│   │   ├── main.py              # FastAPI app factory, /health, X-Request-ID
│   │   └── models.py            # Tenant, Document, AuditLog schema
│   └── tests/
│       └── test_health.py       # API + security config tests
├── frontend/                    # (Planned) React + TypeScript UI
├── infra/                       # (Planned) Azure UAE North IaC
├── evals/                       # (Planned) AI evals & red-team suite
└── docs/                        # (Planned) ADRs & threat model
```
