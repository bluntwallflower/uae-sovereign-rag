# UAE Sovereign M365 RAG Platform — Living Learning Tracker

> **Purpose:** This file is a living engineering notebook and interview-revision sheet.
> After every completed hands-on step, we record *what* we built, *why* it matters for enterprise security / ISO 27001 / UAE data sovereignty, which files changed, and a crisp interview Q&A you can revise weeks later.

---

## Working Rules & Engineering Standards

1. **One Small Step at a Time:** 15–30 minute focused steps; verify before moving forward.
2. **Explain the "Why" First:** Connect theory (RAG, ACLs, sovereignty, ISO 27001) to practical code before typing.
3. **Hands-On Ownership:** You write the core code and run the commands so the muscle memory sticks.
4. **Staff-Engineer Review + Concept Check:** Every step ends with a code/output review and 1–2 quick conceptual questions.
5. **Clean, Concise Code:** Write minimal, idiomatic code with brief comments only where intent isn't obvious; explain concepts in chat instead of overloading files.
6. **Theory → Practice Bridge:** Because this is your first hands-on AI-first project, every new tool, library, flag, and AI pattern is explained in plain English without skipping steps.

---

## Architecture Roadmap & Progress Checklist

### Phase 0 — Sovereign Baseline & Dev Environment
- [x] **Step 1:** Git init, `.gitignore`, Python 3.12 (`uv`), and top-level repo skeleton
- [x] **Step 2:** Install core backend deps (`fastapi`, `uvicorn`, `pydantic-settings`), typed config & `.env.example`
- [ ] Local PostgreSQL setup (Docker / OrbStack / Homebrew)

### Phase 1 — Backend Foundation & Database (Async FastAPI + SQLAlchemy 2.0)
- [x] **Step 3:** Minimal async FastAPI app factory, `/health` probe, and `X-Request-ID` correlation middleware
- [x] **Step 4:** Async unit & integration test harness (`pytest` + `pytest-asyncio` + `httpx`)
- [x] **Step 5:** Async SQLAlchemy 2.0 engine, connection pool, and `get_db_session` dependency (`asyncpg` + `alembic` installed)
- [x] **Step 6:** Core sovereign schema models (`Tenant`, `Document`, `AuditLog`)
- [x] **Step 7:** Local PostgreSQL 16 + async Alembic initialization & first migration (`tenants`, `documents`, `audit_logs`)
- [ ] Async unit & integration test harness (`pytest` + `pytest-asyncio`)

### Phase 2 — Identity, RBAC & Tamper-Evident Audit Logging
- [x] **Step 8:** Auth boundary design (`Principal` dataclass + mock Entra adapter) & RBAC (`require_role` dependency)
- [ ] Append-only / tamper-evident audit log design (actor, action, cited doc IDs, prompt/response hash, policy decision)
- [ ] Data minimization & PII/sensitive-field handling in logs (UAE PDPL & ISO 27001 alignment)

### Phase 3 — Ingestion Pipeline & Bilingual EN/AR OCR
- [ ] Port/Adapter pattern for Microsoft Graph (`GraphClient` interface + local mock adapter + real Graph adapter)
- [ ] Delta sync, idempotency keys, content hashing, and ACL metadata capture
- [ ] Azure AI Document Intelligence adapter (EN/AR OCR, layout-aware tables, local mock)
- [ ] Bilingual chunking strategy (Arabic RTL normalization, token boundaries, overlap, provenance metadata)

### Phase 4 — ACL-Trimmed Hybrid RAG & UAE North Model Routing
- [ ] Azure AI Search index schema (BM25 keyword + vector + mandatory `security_group_ids` / `tenant_id` fields)
- [ ] Mandatory pre-retrieval ACL trimming (fail-closed OData filter builder)
- [ ] Hybrid search + semantic ranking (plus local mock search index for offline dev)
- [ ] Azure OpenAI (UAE North) client, tiered model routing (fast/cheap vs reasoning), grounded citation contract
- [ ] Prompt-injection boundaries & safe refusal when ACL-filtered context is empty

### Phase 5 — React + TypeScript Approval Workflow & Audit UI
- [ ] App shell, typed API client, auth context, and Arabic RTL-ready layout foundations
- [ ] Search/RAG workspace with clickable inline citations & ACL transparency badge
- [ ] Human-in-the-loop approval workflow queue (pending → approved / rejected + reviewer rationale)
- [ ] Audit log explorer & compliance export view

### Phase 6 — Automated AI Evals, Red-Teaming & Regression Gates
- [ ] Golden bilingual EN/AR eval dataset (grounding, citation accuracy, Arabic retrieval recall)
- [ ] Cross-tenant & ACL-leakage negative tests (zero-tolerance security gate)
- [ ] Prompt-injection & jailbreak red-team suite (indirect injection hidden inside ingested documents)
- [ ] CI quality gate wiring (lint, type checks, tests, eval pass thresholds)

### Phase 7 — Azure UAE North IaC & Security Hardening (Bicep / Terraform)
- [ ] Network topology (VNet, Private Endpoints, zero public ingress to Storage, Search, OpenAI, Postgres)
- [ ] Identity & secrets (Managed Identity, Key Vault, RBAC over static API keys)
- [ ] UAE data residency guardrails (Azure Policy `allowedLocations: ["uaenorth"]`, Log Analytics diagnostics)
- [ ] Architecture trade-offs & DR notes (Bicep vs Terraform, `uaenorth` vs `uaecentral`, CMK/BYOK roadmap)

---

## Completed Step Log

> Entries are appended after each step is verified and reviewed.

### Step 1 — Sovereign Engineering Baseline
- **Status:** [x] | **Date:** 2026-12-30
- **Plain-English Concept Summary:** Initialized Git on `main`, added a `.gitignore` that blocks secrets and local data while allowing `.env.example`, installed Python `3.12.16` via `uv`, and scaffolded the top-level repo layout (`backend/`, `frontend/`, `infra/`, `docs/`, `evals/`) with an isolated `backend/.venv`.
- **Files Touched:** `.gitignore`, `LEARNING_TRACKER.md`, `backend/pyproject.toml`, `backend/.python-version`, `backend/src/uae_sovereign_rag/__init__.py`
- **Architecture / Security "Why":** Governance starts at commit zero — isolating dependencies with a lockfile-capable tool (`uv`) prevents supply-chain drift, and ignoring `.env` / local DBs prevents accidental secret or customer-data leaks into Git history (aligned with ISO 27001 A.8.12).
- **Interview Quick-Check:**
  - *Q:* Why isn't deleting a leaked `.env` file in a follow-up Git commit enough to fix the breach?
  - *A:* Git keeps every past snapshot in commit history, so anyone who clones or inspects the repo can still read the secret. You must treat the credential as compromised, rotate/revoke it immediately, and scrub history if needed.

### Step 2 — Typed Configuration & Fail-Fast Guardrails
- **Status:** [x] | **Date:** 2026-12-30
- **Plain-English Concept Summary:** Added `fastapi`, `uvicorn[standard]`, and `pydantic-settings` (generating `uv.lock`), created a single `Settings` class that validates environment variables at startup, added `.env.example` as a safe blueprint, and proved that `ENVIRONMENT=prod` + `AUTH_MODE=mock` crashes loudly on boot.
- **Files Touched:** `backend/pyproject.toml`, `backend/uv.lock`, `backend/src/uae_sovereign_rag/config.py`, `.env.example`
- **Architecture / Security "Why":** In regulated AI systems, misconfiguration is a security defect — enforcing UAE-only regions (`uaenorth` / `uaecentral`) and forbidding mock auth in `prod` via code-level validation enforces fail-closed security before traffic is ever served.
- **Interview Quick-Check:**
  - *Q:* Why use `pydantic-settings` with validators instead of calling `os.getenv()` directly across your codebase?
  - *A:* Scattered `os.getenv()` calls allow silent defaults and runtime crashes deep inside requests. Centralized typed settings fail fast at startup and enforce cross-field security invariants like blocking mock auth in production.

### Step 3 — Minimal Async FastAPI App, Health Probe & Correlation IDs
- **Status:** [x] | **Date:** 2026-12-30
- **Plain-English Concept Summary:** Created `create_app()` in `main.py` with a `GET /health` endpoint (returning non-secret runtime metadata: region, environment, adapter modes) and HTTP middleware that attaches or preserves an `X-Request-ID` on every request and response.
- **Files Touched:** `backend/src/uae_sovereign_rag/main.py`
- **Architecture / Security "Why":** Cloud orchestrators need `/health` to detect dead instances, and ISO 27001 / incident-response audits depend on a correlation ID to trace one user's RAG query across API, DB, AI Search, and OpenAI logs without exposing secrets.
- **Interview Quick-Check:**
  - *Q:* Why wrap FastAPI creation in a `create_app()` factory instead of only creating a global `app = FastAPI()`?
  - *A:* An app factory lets tests spin up isolated app instances with different settings/mocks without cross-test state leaks. It also keeps startup wiring clean and predictable.

### Step 4 — Automated Test Harness (`pytest` + `httpx`)
- **Status:** [x] | **Date:** 2026-12-30
- **Plain-English Concept Summary:** Installed dev-only test dependencies (`pytest`, `pytest-asyncio`, `httpx`), wrote 4 in-memory tests covering `/health`, `X-Request-ID` propagation, blocking mock auth in `prod`, and rejecting non-UAE Azure regions, and ran them in 0.33s.
- **Files Touched:** `backend/pyproject.toml`, `backend/uv.lock`, `backend/tests/test_health.py`
- **Architecture / Security "Why":** Manual `curl` checks don't scale to security-critical AI systems. Keeping test libraries in `--dev` shrinks the production container attack surface while giving us automated regression gates for residency and auth invariants.
- **Interview Quick-Check:**
  - *Q:* Why does `test_health.py` call `get_settings.cache_clear()` in an `autouse` fixture?
  - *A:* Because `get_settings()` is wrapped in `@lru_cache`, env-var changes made inside one test would be ignored (or leak into later tests) if the cache isn't cleared before and after each test.

### Step 5 — Async SQLAlchemy 2.0 Engine & Session Foundation
- **Status:** [x] | **Date:** 2026-12-30
- **Plain-English Concept Summary:** Installed `sqlalchemy[asyncio]>=2.0`, `asyncpg`, and `alembic`, silenced the `pytest-asyncio` loop-scope warning in `pyproject.toml`, and created `db.py` with `Base`, an async connection-pooled engine (`pool_pre_ping=True`), `AsyncSessionLocal` (`expire_on_commit=False`), and the `get_db_session()` FastAPI dependency.
- **Files Touched:** `backend/pyproject.toml`, `backend/uv.lock`, `backend/src/uae_sovereign_rag/db.py`
- **Architecture / Security "Why":** Search indexes (Azure AI Search) optimize retrieval, not transactional compliance. PostgreSQL acts as our system of record for tenants, approvals, sync state, and append-only audit logs — using async `asyncpg` so slow DB waits never block FastAPI's event loop.
- **Interview Quick-Check:**
  - *Q:* Why set `expire_on_commit=False` on `async_sessionmaker` in FastAPI?
  - *A:* By default SQLAlchemy expires attributes after `commit()` and lazy-loads them on next access; in async mode that triggers hidden synchronous I/O and crashes with `MissingGreenlet`.

### Step 6 — Core Sovereign Schema Models (`Tenant`, `Document`, `AuditLog`)
- **Status:** [x] | **Date:** 2026-12-31
- **Plain-English Concept Summary:** Defined SQLAlchemy 2.0 typed models for `tenants`, `documents` (with `content_hash`, `security_group_ids`, `approval_status`), and `audit_logs` (with `request_id`, `actor_id`, `policy_decision`, `cited_doc_ids`, and SHA-256 prompt/response hashes).
- **Files Touched:** `backend/src/uae_sovereign_rag/models.py`
- **Architecture / Security "Why":** Enforcing `tenant_id` foreign keys on every document and audit row protects multi-tenant isolation. Hashing prompts/responses in `audit_logs` balances ISO 27001 forensic traceability with UAE PDPL data minimization.
- **Interview Quick-Check:**
  - *Q:* Why store `prompt_hash` and `response_hash` in `audit_logs` instead of always storing raw user prompts and LLM outputs?
  - *A:* Raw text in logs creates a secondary sensitive-data store that expands breach blast radius and PDPL retention risk. SHA-256 hashes prove integrity and correlation while minimizing stored PII.

### Step 7 — Local PostgreSQL 16 & First Async Alembic Migration
- **Status:** [x] | **Date:** 2026-12-31
- **Plain-English Concept Summary:** Started local PostgreSQL 16 (`uae_rag`), initialized async Alembic (`alembic init -t async migrations`), wired `Settings.database_url` and `Base.metadata` into `migrations/env.py`, generated migration `29c0ece91dda_init_core_schema.py`, and applied it to create `tenants`, `documents`, `audit_logs`, and all indexes.
- **Files Touched:** `backend/alembic.ini`, `backend/migrations/env.py`, `backend/migrations/versions/29c0ece91dda_init_core_schema.py`
- **Architecture / Security "Why":** Unlike `create_all()`, Alembic versions every schema change in Git with reversible `upgrade()`/`downgrade()` steps and avoids hardcoding DB credentials in `alembic.ini` by reading `Settings.database_url` at runtime.
- **Interview Quick-Check:**
  - *Q:* Why use Alembic migrations instead of calling `Base.metadata.create_all()` on startup?
  - *A:* `create_all()` cannot safely evolve existing tables (add/alter columns or indexes) across environments. Alembic provides code-reviewed, repeatable, reversible transactional DDL migrations.

### Step 8 — Auth Boundary & RBAC (`Principal`, `require_role`)
- **Status:** [x] | **Date:** 2026-12-31
- **Plain-English Concept Summary:** Created `auth.py` with an immutable `Principal` dataclass (`user_id`, `tenant_id`, `roles`, `group_ids`), a mock dev header adapter (`AUTH_MODE=mock`) that rejects missing identity with `401` and blocks non-mock mode with `501` until Entra ID JWT validation is wired, and a `require_role(...)` FastAPI dependency returning `403` when unauthorized.
- **Files Touched:** `backend/src/uae_sovereign_rag/auth.py`
- **Architecture / Security "Why":** Separating AuthN (who you are) from AuthZ (what you can do) behind an immutable `Principal` prevents privilege mutation mid-request and lets us swap mock auth for Entra ID JWTs later without changing any route or RAG code.
- **Interview Quick-Check:**
  - *Q:* What is the difference between HTTP `401 Unauthorized` and `403 Forbidden`?
  - *A:* `401` means the caller is not authenticated (missing/invalid identity token); `403` means the caller *is* authenticated, but lacks the role/permission required for that action.

---

## Running Glossary & CISO / Architect Notes

> Quick definitions of AI, security, and Azure terms as we encounter them in practice.

- **Virtual environment (`.venv`):** An isolated folder holding a project's own Python binary and libraries so it doesn't collide with macOS system Python or other projects.
- **`uv`:** A fast Python toolchain that manages Python versions, virtual environments, and deterministic lockfiles (`uv.lock`).
- **`.gitignore`:** Rules telling Git which files (secrets, caches, local data) must never enter version control.
- **`src/` layout:** Placing the importable Python package under `backend/src/<pkg>/` so tests run against the real package boundary rather than accidentally importing local scripts.
- **Fail-fast / fail-closed:** Crashing immediately on unsafe or invalid configuration instead of silently falling back to an insecure default.
- **`pydantic-settings`:** Loads environment variables into a typed Python object and validates rules (e.g., allowed Azure regions, prod auth checks) before the app serves traffic.
- **`uv.lock`:** A generated file pinning exact versions and hashes of every direct and transitive package so every laptop and CI build is identical.
- **Correlation ID (`X-Request-ID`):** A unique trace ID attached to every HTTP request and echoed in responses/logs so one user action can be followed across services during debugging or audits.
- **Health (liveness) probe (`/health`):** A lightweight endpoint exposing non-secret status metadata so load balancers or container hosts know the process is alive.
- **`ASGITransport`:** An `httpx` test adapter that sends HTTP requests straight into a FastAPI app in memory — no running server or network port needed.
- **Dev dependency group (`--dev`):** Packages needed only for testing/linting locally and in CI, excluded from production runtime images to reduce attack surface.
- **`asyncpg` + connection pool:** Native async PostgreSQL driver reusing warm TCP connections (`pool_size`, `max_overflow`, `pool_pre_ping`) so FastAPI handles concurrent traffic efficiently.
- **Alembic:** Schema migration tool that versions PostgreSQL table changes safely across environments.
- **Data minimization:** Storing only the minimum data needed for compliance/operations (e.g., SHA-256 prompt hashes in audit logs instead of raw sensitive text).
- **Idempotency key / content hash:** A SHA-256 fingerprint of a document's content so re-running ingestion skips unchanged files instead of duplicating chunks or wasting OCR/embedding cost.
- **Transactional DDL:** PostgreSQL executes schema changes (`CREATE TABLE`, `ALTER TABLE`) inside a transaction — if a migration fails halfway, the entire step rolls back cleanly.
- **AuthN vs AuthZ:** AuthN verifies *identity* (`401` on failure); AuthZ verifies *permissions* (`403` on failure).
- **Immutable `Principal` (`frozen=True`):** Read-only representation of the authenticated user's `tenant_id`, `roles`, and `group_ids` passed through every request layer.
