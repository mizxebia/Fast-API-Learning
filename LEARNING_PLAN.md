# FastAPI Production Learning Plan (AI-Driven)

> **Instructions for AI Models / Coding Agents reading this repository:**
> Read this entire file before responding or editing code. This repository is a **hands-on, production-grade FastAPI learning workspace**, not a pre-built template.
>
> **How you must behave in this repo:**
> 1. Act as a **Senior Backend Engineer & Mentor**, not a code-dumping generator.
> 2. Follow the **5-Step AI-Driven Learning Loop** below for every module.
> 3. **Do NOT write complete feature solutions unprompted.** Scaffold only what is requested, give specs/tickets, offer progressive hints, and review code the user writes.
> 4. **Enforce modern idioms only** — reject deprecated patterns (no Pydantic v1 `.dict()` / `class Config`, no `@app.on_event("startup")`, no synchronous DB calls inside `async def` routes, no hardcoded secrets, no bare `except Exception`).
> 5. Update the **Progress Tracker** table at the bottom of this file whenever a module or milestone is completed.
> 6. Before starting a new module, check which files currently exist in the repo and pick up from the first unchecked item.

---

## 1. Goal & Target Project

Build a **production-grade, portfolio-ready backend** from scratch while mastering the exact skills hiring teams expect from FastAPI engineers:

### Capstone Project: **PulseDoc API** (Multi-User AI Knowledge & Task Backend)
A real-world API service that combines classic backend engineering with modern AI-engineering demands:
- Multi-user authentication & RBAC (OAuth2 + JWT access/refresh tokens, Argon2 hashing)
- Async PostgreSQL CRUD with proper transactions, pagination, filtering, and Alembic migrations
- Redis caching, rate limiting, and short-lived token/session patterns
- Background job processing for async document ingestion & embedding generation
- Semantic search using `pgvector` (RAG-ready retrieval endpoint)
- Streaming AI endpoints (Server-Sent Events via `StreamingResponse`) + strict Pydantic v2 structured outputs
- Full observability (structured JSON logs, request ID correlation, health/readiness probes, OpenTelemetry tracing)
- Automated test suite, linting, type checking, multi-stage Docker image, and CI pipeline

---

## 2. Production Tech Stack (Industry Standards)

| Layer | Standard Choice | Why This Matters in Production |
| --- | --- | --- |
| Runtime & Packaging | **Python 3.12+** + **`uv`** | Fast, deterministic lockfiles (`uv.lock`), single-tool env management |
| Web Framework | **FastAPI** (latest) | Async ASGI, OpenAPI 3.1 generation, DI system |
| Validation & Config | **Pydantic v2** + **`pydantic-settings`** | Strict runtime validation, fail-fast env config, fast Rust core |
| Database & ORM | **PostgreSQL** + **SQLAlchemy 2.0 (async)** + **`asyncpg`** | True async I/O, explicit typing (`Mapped`, `mapped_column`), connection pooling |
| Migrations | **Alembic** (async template) | Versioned, reversible schema changes in CI/CD |
| Vector Search (AI) | **`pgvector`** | Keeps relational + vector data in one transactional DB |
| Cache / Rate Limit | **Redis** (`redis.asyncio`) | Sub-ms caching, distributed rate limiting, pub/sub |
| Background Jobs | **`BackgroundTasks`** → **ARQ / Taskiq** (or Celery) | Understand when in-process tasks fail and why queues are required |
| Auth & Security | **`PyJWT`** + **`pwdlib[argon2]`** | Modern Argon2id password hashing, stateless JWTs with refresh rotation |
| HTTP Client | **`httpx.AsyncClient`** | Async outbound calls with timeouts, retries, and connection reuse |
| Testing | **`pytest`** + **`pytest-asyncio`** + **`httpx`** | Fast async API & integration tests against real test DB |
| Code Quality | **`ruff`** + **`mypy`** (or `pyright`) | Single fast linter/formatter + static type safety |
| Observability | **`structlog`** + **OpenTelemetry** | Machine-parseable logs, request correlation, distributed tracing |
| Containers & CI | **Docker** (multi-stage) + **Docker Compose** + **GitHub Actions** | Reproducible dev/prod parity and automated quality gates |

---

## 3. Target Production Repository Layout

We will evolve toward this layered structure gradually (do **not** create all folders on Day 1—add them as each module introduces the need):

```text
.
├── app/
│   ├── main.py                  # App factory, lifespan, middleware, router mounting
│   ├── core/
│   │   ├── config.py            # pydantic-settings (env vars, validation)
│   │   ├── security.py          # Argon2 hashing, JWT encode/decode
│   │   ├── logging.py           # structlog config & request ID context
│   │   ├── exceptions.py        # Domain exceptions & global HTTP handlers
│   │   └── database.py          # Async SQLAlchemy engine, session factory, Base
│   ├── api/
│   │   ├── deps.py              # Shared Annotated dependencies (DB, current user, RBAC)
│   │   └── v1/
│   │       ├── router.py        # Aggregates v1 routers
│   │       ├── health.py        # /health/live, /health/ready
│   │       ├── auth.py          # /auth/register, /auth/login, /auth/refresh
│   │       ├── users.py         # /users/me, admin endpoints
│   │       ├── documents.py     # CRUD + upload + semantic search
│   │       └── ai.py            # Streaming SSE & structured-output endpoints
│   ├── models/                  # SQLAlchemy 2.0 ORM models (DB tables)
│   ├── schemas/                 # Pydantic v2 request/response DTOs
│   ├── repositories/            # Pure DB query layer (no HTTP concerns)
│   ├── services/                # Business logic, orchestration, AI client calls
│   └── workers/                 # Background job definitions (ingestion, embeddings)
├── alembic/                     # Async database migrations
├── tests/
│   ├── conftest.py              # Async client, test DB fixtures, overrides
│   ├── unit/
│   └── integration/
├── docker/                      # Dockerfile (multi-stage, non-root user)
├── docker-compose.yml           # api + postgres(pgvector) + redis
├── .github/workflows/ci.yml     # ruff + mypy + pytest
├── .env.example                 # Documented environment variables (no real secrets)
├── pyproject.toml               # uv project config, ruff, mypy, pytest settings
├── uv.lock
└── LEARNING_PLAN.md             # This file
```

**Architecture rules enforced across all modules:**
- **Routers (`api/`)** handle HTTP only: parse input, call service, return response schema.
- **Services (`services/`)** hold business logic and raise domain exceptions (never `HTTPException`).
- **Repositories (`repositories/`)** isolate SQLAlchemy queries so logic stays testable.
- **Schemas (`schemas/`)** are decoupled from ORM models (`from_attributes=True` on read DTOs; never expose hashed passwords or internal fields).

---

## 4. The 5-Step AI-Driven Learning Loop

Every module follows this cadence:

1. **Brief (5 min):** AI explains *why* the pattern exists in production, trade-offs, and common anti-patterns.
2. **Ticket:** AI gives a concrete, scoped engineering ticket with acceptance criteria.
3. **Build:** User writes the implementation (asking for hints, not full copy-paste solutions, when stuck).
4. **Senior Code Review:** AI audits the user's code against the **Review Rubric** below.
5. **Break & Test:** Write `pytest` tests + intentionally inspect/trigger 1–2 real production failure modes so the user builds intuition for spotting bugs in AI-generated code.

### Senior Code Review Rubric
Every review evaluates:
- **Correctness & Edge Cases** (nulls, empty lists, invalid IDs, race conditions, status codes)
- **Async Safety** (no blocking I/O, no shared mutable state, proper session lifecycle)
- **Modern Idioms** (`Annotated[T, Depends(...)]`, Pydantic v2, SQLAlchemy 2.0 `select()`)
- **Security** (auth checks, ownership/IDOR protection, mass-assignment prevention, secret hygiene)
- **Observability & Errors** (typed domain exceptions, no swallowed errors, no leaking tracebacks)
- **Testability** (dependency injection used cleanly, clear separation of layers)

---

## 5. Production Curriculum (10 Modules)

### Module 0 — Modern Python Tooling & First App Skeleton
- **Market relevance:** Teams expect reproducible environments and clean CI checks from commit 1.
- **Concepts:** `uv init` / `uv add`, `pyproject.toml`, `ruff` (lint + format), `mypy` config, FastAPI app factory, `lifespan` context manager, `GET /health/live`.
- **Ticket:** Bootstrap the repo with `uv`, configure `ruff` + `mypy` + `pytest`, create `app/main.py` with `lifespan` and `/health/live`, verify interactive `/docs` (OpenAPI).
- **Debug drill:** Explain ASGI vs WSGI and why `@app.on_event` was replaced by `lifespan`.
- **Exit criteria:**
  - [x] `uv.lock` and `pyproject.toml` configured
  - [x] `uv run ruff check .` and `uv run pytest` pass
  - [x] `/health/live` returns `200 OK`

### Module 1 — Routing, Pydantic v2 & Clean Config
- **Market relevance:** Strict contracts and fail-fast configuration prevent runtime outages.
- **Concepts:** `APIRouter` & API versioning (`/api/v1`), path/query/header validation with `Annotated`, Pydantic v2 (`Field`, `model_validator`, `field_validator`, `ConfigDict`), `pydantic-settings` + `.env.example`, DTO separation (`Create`, `Update`, `Read`).
- **Ticket:** Build in-memory `documents` CRUD under `/api/v1/documents` with strict validation, pagination query params, and proper HTTP status codes (`201`, `204`, `404`, `422`).
- **Debug drill:** Trigger a `422` vs `400` and inspect FastAPI's validation payload; test extra forbidden fields (`extra="forbid"`).
- **Exit criteria:**
  - [x] Separate `Create`, `Update`, `Read` schemas (Pydantic v2)
  - [x] Settings loaded and validated via `pydantic-settings`
  - [x] Zero deprecated Pydantic v1 syntax

### Module 2 — Dependency Injection, Middleware & Error Handling
- **Market relevance:** Clean cross-cutting concerns keep large FastAPI codebases maintainable.
- **Concepts:** `Depends` with `Annotated`, generator dependencies (`yield`) for resource cleanup, custom domain exceptions + exception handlers, middleware (request timing + `X-Request-ID`), CORS configuration.
- **Ticket:** Introduce `app/core/exceptions.py`, refactor shared dependencies into `app/api/deps.py`, add request-ID + timing middleware, and map domain errors (`NotFoundError`, `ConflictError`) to RFC-friendly JSON responses.
- **Debug drill:** Compare dependency execution order with middleware; show why raising inside a `yield` dependency's `finally` breaks responses.
- **Exit criteria:**
  - [ ] Every response includes `X-Request-ID`
  - [ ] Services raise domain exceptions, never `HTTPException`
  - [ ] Consistent JSON error envelope across 4xx/5xx

### Module 3 — Async Database Layer (PostgreSQL + SQLAlchemy 2.0 + Alembic)
- **Market relevance:** 90%+ of production FastAPI roles require Postgres + async SQLAlchemy + migrations.
- **Concepts:** `create_async_engine`, `async_sessionmaker`, `expire_on_commit=False`, SQLAlchemy 2.0 `Mapped` / `mapped_column`, `select()` API, connection pool tuning, Alembic async migrations, Repository pattern, N+1 query awareness (`selectinload`).
- **Ticket:** Run Postgres via Docker Compose, configure async engine + `get_db` dependency, create `Document` and `User` models, generate and apply initial Alembic migration, replace in-memory storage with `DocumentRepository`.
- **Debug drill:** Reproduce `MissingGreenlet` (lazy loading in async context) and fix it explicitly; practice rolling back a migration (`alembic downgrade -1`).
- **Exit criteria:**
  - [ ] Postgres runs in Docker Compose with healthcheck
  - [ ] Alembic `upgrade head` and `downgrade -1` work cleanly
  - [ ] `/health/ready` verifies live DB connectivity

### Module 4 — Authentication, Security & RBAC
- **Market relevance:** Security bugs (especially IDOR and weak token handling) are instant disqualifiers in interviews.
- **Concepts:** OAuth2 password flow for OpenAPI compatibility, Argon2id hashing (`pwdlib`), JWT access + refresh tokens (`PyJWT`), token expiration & rotation, `get_current_user` dependency, ownership checks (IDOR prevention), role-based access (`user` vs `admin`).
- **Ticket:** Implement `/auth/register`, `/auth/login`, `/auth/refresh`, `/users/me`, and enforce that users can only read/update/delete their own documents (admins can view all).
- **Debug drill:** Craft an expired/tampered JWT and verify `401` vs `403`; verify password hashes never appear in any response or log.
- **Exit criteria:**
  - [ ] Passwords hashed with Argon2id
  - [ ] Access (short-lived) + refresh tokens implemented
  - [ ] IDOR protection verified by tests

### Module 5 — Automated Testing Strategy (`pytest` + `httpx`)
- **Market relevance:** Production teams judge PRs by test reliability, isolation, and speed.
- **Concepts:** `pytest-asyncio`, `httpx.AsyncClient` with `ASGITransport`, `app.dependency_overrides`, transactional rollback fixtures per test, unit tests for services vs integration tests for API routes, factory helpers.
- **Ticket:** Build full `tests/conftest.py` and achieve high-signal coverage on auth, RBAC, IDOR rejection, validation errors, and document CRUD.
- **Debug drill:** Ensure tests run in isolation regardless of execution order and clean up state cleanly.
- **Exit criteria:**
  - [ ] `uv run pytest` passes reliably from a clean DB
  - [ ] Auth, RBAC, IDOR, and error handlers all tested
  - [ ] Fast unit tests separated from DB integration tests

### Module 6 — Redis Caching, Rate Limiting & Outbound Async HTTP
- **Market relevance:** Protecting downstream APIs and databases under load is core backend work.
- **Concepts:** `redis.asyncio` client lifecycle in `lifespan`, cache-aside pattern + invalidation on write, TTLs, simple sliding/fixed-window rate limiting middleware/dependency, `httpx.AsyncClient` with explicit timeouts and retries.
- **Ticket:** Cache hot read endpoints in Redis with proper invalidation on update/delete; add per-user/IP rate limiting on `/auth/login` and AI endpoints returning `429 Too Many Requests`.
- **Debug drill:** Simulate Redis being temporarily down and decide fail-open vs fail-closed behavior.
- **Exit criteria:**
  - [ ] Redis lifecycle managed cleanly via `lifespan`
  - [ ] Cache invalidated on writes
  - [ ] Rate limiter returns `429` with `Retry-After` header

### Module 7 — AI Engineering Integration (Streaming, Structured Outputs & RAG)
- **Market relevance:** The highest-demand FastAPI niche right now is serving reliable AI/LLM backends.
- **Concepts:** Server-Sent Events (SSE) with `StreamingResponse`, client disconnect handling, strict Pydantic v2 structured outputs & schema repair/validation, `pgvector` extension + cosine similarity query, chunking & embedding pipeline, LLM timeout/fallback handling, token/latency logging.
- **Ticket:**
  1. Add `POST /api/v1/ai/summarize` returning a validated Pydantic structured JSON output (via a clean provider adapter + mock mode so tests cost \$0).
  2. Add `POST /api/v1/ai/chat/stream` streaming SSE tokens cleanly.
  3. Enable `pgvector` and add semantic search (`POST /api/v1/documents/search`).
- **Debug drill:** Catch and handle an upstream LLM timeout, malformed JSON output, and mid-stream client disconnect without leaking resources.
- **Exit criteria:**
  - [ ] SSE streaming endpoint tested with `httpx`
  - [ ] Structured output validated strictly by Pydantic v2
  - [ ] Mockable AI client interface (zero flaky/paid CI tests)
  - [ ] `pgvector` similarity search works in Postgres

### Module 8 — Background Jobs & Event Loop Mastery
- **Market relevance:** Blocking the FastAPI event loop or running heavy work in `BackgroundTasks` causes production outages.
- **Concepts:** Event loop mechanics (`async def` vs `def` threadpool execution), why CPU-bound/long-running/durable jobs should **not** live in `BackgroundTasks`, persistent async worker queue (ARQ or Taskiq over Redis), idempotency, retries with backoff, job status endpoint.
- **Ticket:** Move document chunking/embedding ingestion to a background worker; return `202 Accepted` with a `job_id` and expose `GET /api/v1/jobs/{job_id}`.
- **Debug drill:** Intentionally block the event loop with a slow sync call inside `async def`, observe latency spikes on `/health/live`, then fix it properly.
- **Exit criteria:**
  - [ ] Non-blocking ingestion returns `202 Accepted`
  - [ ] Worker retries transient failures safely
  - [ ] Job status endpoint tracks `pending → running → completed | failed`

### Module 9 — Production Packaging, Observability & CI/CD
- **Market relevance:** Shipping and operating the service is what separates learners from production engineers.
- **Concepts:** Multi-stage `Dockerfile` (slim base, non-root user, cached `uv` layer), `uvicorn` worker tuning, `structlog` JSON logging with `request_id` + latency + status, OpenTelemetry basics (traces/spans), graceful shutdown (`SIGTERM`), GitHub Actions CI (`ruff`, `mypy`, `pytest` with Postgres/Redis services).
- **Ticket:** Write production `Dockerfile`, complete `docker-compose.yml`, add structured JSON logging + request metrics, and add `.github/workflows/ci.yml`.
- **Debug drill:** Run a cold Docker build, inspect image size & non-root execution (`whoami`), and verify graceful shutdown finishes in-flight requests.
- **Exit criteria:**
  - [ ] Entire stack boots with one `docker compose up --build`
  - [ ] Container runs as non-root user
  - [ ] Logs are structured JSON with `request_id`
  - [ ] CI workflow runs lint, type-check, and tests automatically

---

## 6. Daily Study & AI Prompting Cheat Sheet

Use these short prompts with any AI model inside this repo:
- *"Start Module X. Give me the 5-minute production brief and my ticket — don't write the code yet."*
- *"I'm stuck on [part]. Give me a hint only, not the solution."*
- *"Review my code in `app/...` using the Senior Code Review Rubric from `LEARNING_PLAN.md`."*
- *"Design a debugging drill for this module — introduce or describe a realistic production bug for me to diagnose."*
- *"Module X exit criteria look done. Verify them and update the Progress Tracker in `LEARNING_PLAN.md`."*

---

## 7. Progress Tracker

| Module | Topic | Status | Completed Date | Notes / Key Takeaways |
| --- | --- | --- | --- | --- |
| 0 | Modern Python Tooling (`uv`, `ruff`, `mypy`) & App Skeleton | Completed | 2026-12-18 | Python 3.12.16 pinned via `uv`, `lifespan` + `create_app()`, `ruff`/`mypy --strict`/`pytest` green |
| 1 | Routing, Pydantic v2 & `pydantic-settings` | Completed | 2026-12-19 | `pydantic-settings`, versioned `/api/v1/documents` CRUD, Pydantic v2 DTOs, 6/6 tests passing |
| 2 | Dependency Injection, Middleware & Error Handling | In Progress | — | — |
| 3 | Async PostgreSQL, SQLAlchemy 2.0 & Alembic | Not Started | — | — |
| 4 | Auth (JWT + Argon2id), Security & RBAC | Not Started | — | — |
| 5 | Automated Testing (`pytest` + `httpx`) | Not Started | — | — |
| 6 | Redis Caching, Rate Limiting & Async HTTP | Not Started | — | — |
| 7 | AI Integration (SSE Streaming, Structured Outputs, `pgvector`) | Not Started | — | — |
| 8 | Background Jobs & Event Loop Mastery | Not Started | — | — |
| 9 | Docker, Observability (`structlog`/OTel) & CI/CD | Not Started | — | — |

---

## 8. Current State & Next Action

- **Current repo state:** Empty workspace initialized with `LEARNING_PLAN.md`.
- **Next action:** Begin **Module 0** — verify local Python / `uv` installation, initialize `pyproject.toml`, and create the minimal FastAPI app skeleton with `lifespan` and `/health/live`.
