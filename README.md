<div align="center">

# ◫ Hypothiq

**From hypothesis to confident decisions.**

A local, synthetic-first A/B experimentation workbench that puts **statistical validity and safety guardrails before rollout advice** — with zero live traffic changes and zero external AI calls.

[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Next.js 16](https://img.shields.io/badge/Next.js-16.5-000000?logo=nextdotjs&logoColor=white)](apps/web/package.json)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.6.0-009688?logo=fastapi&logoColor=white)](services/api/app/main.py)
[![PostgreSQL 17](https://img.shields.io/badge/PostgreSQL-17%20RLS-4169E1?logo=postgresql&logoColor=white)](compose.yaml)
[![Data: Synthetic Only](https://img.shields.io/badge/Data-Synthetic%20Only-4b40cf)](docs/data_register.md)

[Watch the synthetic walkthrough (MP4, 3m 14s)](docs/Hypothiq-demo.mp4) · [Owner Handoff](docs/owner_handoff.md) · [Statistical Contract](docs/statistical_methodology.md) · [Verification Report](docs/evaluation_report.md)

</div>

---

## Why Hypothiq?

Most experiment calculators stop at *"B beat A with p = 0.03."* In practice, that invites bad launches: sample ratio mismatch (SRM), missing outcome follow-up, premature peeking, post-treatment exposure filtering, or statistically significant lifts that are too small to matter or hurt error rates.

**Hypothiq enforces an end-to-end, validity-first workflow** on deterministic synthetic trials and permitted fictional CSV exports:

1. **Pre-register & lock** a hypothesis, estimand (`B − A` over all eligible assigned users), MDE, practical threshold, and error guardrail before inspecting outcomes.
2. **Calculate power & duration** using pinned fixed-horizon routines (`pooled-normal-v1` for binary rates, `equal-sd-t-v1` for continuous outcomes).
3. **Validate data before inference** across 8 checks — if assignment conflicts, missing primary outcomes, SRM (`p < 0.001`), or incomplete observation windows fail, **primary inference is withheld**.
4. **Separate benefit from safety** using Newcombe / Welch confidence intervals, a one-sided signed guardrail bound, exploratory pre-treatment segments (`n ≥ 30` per arm), and isolated supplemental methods (Beta posteriors & OLS HC3 CUPED).
5. **Record a human decision** in an append-only audit trail (requiring an explicit override rationale if shipping against the engine's advice) and export Markdown or formula-safe CSV reports.

![Hypothiq Architecture & Decision Contract](docs/assets/infographic-pipeline.png)

---

## Inside the Workbench

### Synthetic Fixture Library & DemoCart v1 (`/`)
Inspect four seeded 1,000-row fictional DemoCart checkout fixtures (`aa`, `ab`, `srm`, `missing`) with generator parameters, provenance manifests, and SHA-256 checksums.

![Hypothiq Synthetic Fixture Library](docs/assets/ui-library.png)

<details>
<summary><strong>Seeded fixtures & interactive simulator scenarios</strong></summary>

| Fixture / Scenario | Condition Injected | Expected Engine Gate / Recommendation |
| --- | --- | --- |
| `ab` (Benefit) | +1 pp (v1 CSV) or +4 pp (v2 simulator) | `WAIT` (at 1k rows) → `CONSIDER_PHASED_ROLLOUT` (at 32k rows) |
| `aa` (No effect) | 0 pp true lift | `INCONCLUSIVE` |
| `small` | +0.5 pp lift below +1 pp practical threshold | `SMALL_EFFECT` |
| `harm` | Negative primary lift | `DO_NOT_ROLLOUT` |
| `error` | 10% B vs 2% A checkout errors | `STOP` |
| `srm` | 60/40 assignment vs 50/50 plan | `INVESTIGATE` *(inference withheld)* |
| `missing` / `conflict` / `filtered` | Missing B outcomes, conflicting arms, or missing attestation | `INVESTIGATE` *(inference withheld)* |
| `immature` / `short` | Incomplete 7-day window or below target sample size | `WAIT` *(inference withheld)* |

</details>

---

### Method Notes & Monte Carlo Calibration (`/methods`)
Built-in documentation explains intention-to-treat rules, validity checks, Newcombe vs. Welch intervals, and reproducible 10,000-trial calibration checks.

![Hypothiq Method Notes & Synthetic Calibration](docs/assets/ui-methods.png)

---

### Offline Uplift Lab (`/uplift`)
An isolated synthetic benchmark (12,000 train / 4,000 dev / 4,000 held-out test units) comparing **T-learner**, **S-learner**, **Constant ATE**, and **Response Propensity** ranking without leaking evaluation truth into model inputs.

![Hypothiq Offline Uplift Lab](docs/assets/ui-uplift.png)

---

## Verified Synthetic Benchmarks

All evaluations in `evals/results/` run deterministically from locked seeds on synthetic distributions.

![Hypothiq Synthetic Benchmarks Infographic](docs/assets/infographic-evals.png)

```mermaid
flowchart LR
    A[Lock Plan + Power<br/>SHA-256 Digest] --> B[CSV Upload or<br/>Simulator v2]
    B --> C{8 Validity Checks<br/>SRM, Coverage, Horizon}
    C -->|Critical Fault / Unattested| D[INVESTIGATE<br/>Inference Withheld]
    C -->|Immature / Short N| E[WAIT<br/>Inference Withheld]
    C -->|Passed| F[Frequentist ITT Engine<br/>+ 1-Sided Guardrail]
    F --> G[Human Decision Memo<br/>+ MD / CSV Export]
```

---

## Architecture at a Glance

| Layer | Implementation | Key Safeguards |
| --- | --- | --- |
| **Web UI** | Next.js 16, React 19, TypeScript ([apps/web](apps/web)) | Zero chart/UI bloat; per-origin 256-bit local bearer key; static `/methods` & `/uplift` |
| **API** | FastAPI, Pydantic, SQLAlchemy Core ([services/api](services/api)) | OpenAPI-typed client; 50 MB / 100k row bounds; workspace HMAC-SHA256 pseudonymization |
| **Stat Engine** | Pure Python, NumPy, SciPy, statsmodels ([packages/stat_engine](packages/stat_engine)) | Zero HTTP/DB coupling; `itt-1.0` contract; isolated Beta & HC3 CUPED supplements |
| **Worker** | PostgreSQL `FOR UPDATE SKIP LOCKED` ([services/worker](services/worker)) | `hypothiq_worker` role; 5-min leases with 60s heartbeat; 3-attempt retry fencing |
| **Database** | PostgreSQL 17 + Alembic (`m0 → m1 → m6`) ([migrations](services/api/migrations)) | Row-Level Security (`SET LOCAL ROLE hypothiq_app`), immutable plans/runs, cascading delete |
| **Uplift Lab** | scikit-learn Logistic S/T-learners ([packages/uplift](packages/uplift)) | Holdout isolation; 200× arm-stratified bootstrap; policy value & regret |

---

## Quick Start (Local)

### Prerequisites
- **Git**, **uv** (`0.12+`), **Node.js 24** with **npm 11**
- **Docker Desktop** (Linux containers) — *required by FastAPI, Alembic migrations, and the Postgres RLS worker*

### 1. One-command full stack launch
From the repository root:

```sh
uv run --no-project --python 3.12 infra/start.py
```

This generates `.env` if missing, installs locked Python & Node dependencies, starts PostgreSQL 17 on loopback port `56437`, runs Alembic migrations (`m0 → m6`), seeds `data/synthetic/` + `data/manifests/`, and launches **FastAPI**, the **worker**, and **Next.js**:

- **Web Workbench:** http://127.0.0.1:3000
- **API Readiness:** http://127.0.0.1:8000/api/v1/health/ready

> **Tips:**
> - Pass `--setup-only` to prepare `.env`, Postgres, migrations, and fixtures without starting dev servers.
> - Subsequent launches can run `docker compose up -d --wait` followed by `uv run --locked python -m infra.dev`.
> - If port `3000` is busy, set `$env:WEB_PORT="3018"` (PowerShell) or `WEB_PORT=3018` before launch; set `HYPOTHIQ_DB_PORT` before first setup if `56437` is taken.
> - Local workspace access uses a generated bearer token in `localStorage`. Export or delete your workspace via **Workspace settings** before clearing browser storage.

### 2. Frontend-only preview (no Docker / Postgres required)
If you only want to inspect the fixture library (`/`), methodology (`/methods`), and uplift lab (`/uplift`):

```sh
npm --prefix apps/web ci
npm --prefix apps/web run dev
```

*(Note: `/workspace` requires the FastAPI backend and PostgreSQL to create workspaces, lock plans, and run simulations.)*

---

## Guided Walkthrough (5 Minutes)

1. Open `/workspace`, keep the fictional checkout defaults (`10%` baseline, `+1 pp` MDE, `1,000` users/day), click **Calculate sample size** (`14,751` per arm, `37` total days), inspect the power curve, check approval, and **Lock plan**.
2. Run the **Benefit** simulation (`32,000` users, seed `42`). Review the 8 validity checks first, then the Newcombe confidence interval, signed error guardrail bound, exploratory segments, Bayesian/CUPED supplements, and the 4-question **Evidence guide**.
3. Record a human decision memo and export **Markdown** or **CSV**.
4. Run **Allocation mismatch** (`srm`) on the same plan and confirm primary inference is withheld (`INVESTIGATE`).
5. Try uploading a CSV from `data/synthetic/` via **Import synthetic CSV** to inspect column alias mapping, checksum confirmation, and exploratory labeling.

---

## Verification & Test Suite

Run from a clean checkout with development servers stopped (uses GNU Make or `mingw32-make` on Windows):

```sh
make setup
make migrate
make seed-demo
make schema
make test
make eval-stats eval-advanced eval-uplift
npm --prefix apps/web run build
cd apps/web && npx playwright install chromium --only-shell && cd ../..
make e2e
uv run --locked python -m evals.scripts.load
```

Playwright E2E tests spin up temporary web/API servers on ports `3217` and `8217` and drain worker jobs against local Postgres. Pass `RECORD_DEMO=yes` to record the walkthrough video. See [.github/workflows/ci.yml](.github/workflows/ci.yml) for the full CI pipeline (including `ruff`, `mypy`, `pytest`, `tsc`, `vitest`, `playwright`, `npm audit`, `pip-audit`, and `gitleaks`).

---

## Scope, Limitations & Documentation

This is a **local synthetic evaluation build** — not hosted, multi-tenant production software:
- **Single owner per local workspace** using browser-generated loopback credentials (`APP_ENV=local` must never be exposed publicly; production OIDC/RS256 requires external issuer/JWKS setup and a login UI).
- **Single error guardrail** (`guardrail_error`, family size 1); sequential testing, cluster designs, aggregate-only imports, and multi-guardrail families are outside this build.
- **Deterministic Evidence Guide** (`/copilot/query`) answers 4 exact read-only questions from stored run artifacts and abstains on everything else — no external LLM or vector store.
- **Never supply real or private user data.**

<details>
<summary><strong>Full documentation index</strong></summary>

- [Master Specification](docs/HYPOTHIQ_MASTER_PLAN.md) — full product, statistical, and architectural spec
- [Evaluation Report](docs/evaluation_report.md) — milestone verification results (M0–M6) and known blockers
- [Owner Handoff](docs/owner_handoff.md) — acceptance exercises and remaining production/governance work
- [Architecture & Trust Boundaries](docs/architecture.md) — request lifecycle, RLS, worker leases, and limits
- [ADR Register](docs/adr/README.md) — architecture decisions `001`–`015`
- [Statistical Methodology](docs/statistical_methodology.md) — estimands, tests, guardrails, and supplements
- [Data Register](docs/data_register.md) — permitted synthetic fixtures and schema contract
- [Uplift Model Card](docs/model_card.md) — synthetic uplift generator, metrics, and limitations
- [Decision Case Study](docs/decision_case_study.md) — DemoCart checkout walkthrough analysis
- [Product Brief](docs/prd.md) & [Agent Rules](AGENTS.md)

</details>
