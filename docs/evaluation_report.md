# Hypothiq local release verification

## M6 · 18 December 2026

The local fallback works end to end on Windows. All results below concern synthetic data.

| Check | Actual result |
| --- | --- |
| Clean setup | Extracted source into a separate directory, installed from lockfiles, generated local credentials, started a fresh isolated PostgreSQL volume and applied migrations through m6. |
| Python | 39 passed. Final local pytest run took 7.77 seconds. Clean checkout also passed all 39. |
| Static checks | Ruff lint and format, mypy on 36 source files and TypeScript passed. |
| Web | One Vitest check and four Chromium tests passed with recording enabled. The four include the optional 193.52-second silent walkthrough. The production build generated six static pages including framework routes. |
| Security | Tenant denial, RLS visibility, locked plan update refusal, local token rejection outside development, upload limits, revision conflict, redaction, deletion, retry exhaustion and lease recovery passed. |
| Recovery | Restored a local pg_dump into a separate database. Confirmed m6, one inserted probe and eight policies. This was a smoke test, not disaster recovery certification. |
| Scans | npm reported zero known vulnerabilities. pip-audit reported none for scanned dependencies, excluding the editable local engine. Gitleaks passed on the extracted distribution. The whole development directory includes ignored local credentials and must never be distributed. |
| Performance | See evals/results/load.json. One job at a time with FastAPI TestClient and Docker PostgreSQL. Measured enqueue through commit at 0.085 s for 1k, 0.394 s for 10k and 4.627 s for 100k. The first two were under target. At 10k, p95 over 25 scoped reads was 20.2 ms. These measurements precede final role and covariate-diagnostic refinements. |
| Stress simulations | 5,000 trials, seed 7019. One final look rejected 4.50% of null trials. Checking 20 times rejected 24.60%. Error-bound pass rate at the harm margin was 5.06%. The skewed unequal-variance Welch null rate was 5.02%. See evals/results/stress.json. |

The new request-size middleware initially rejected bodyless DELETE requests. The clean checkout and browser walkthrough reproduced this. After the fix, both passed. The recorded case study is documented in decision_case_study.md.

### Limits and remaining acceptance work

Local evidence cannot establish production readiness. There was no GitHub push, hosted CI run, public deployment, real data ingestion, paid provider, human usability session or concurrent production stress test. The app supports a single owner per local workspace and one error guardrail. Real multi-user membership, production sign-in, configurable calendar cutoffs, automated retention, a second refund guardrail and a live model-backed assistant are outside the delivered build. The uplift page shows a reproducible offline benchmark. See owner_handoff.md before extending or publishing.

---
# M0 verification · 18 December 2026

Local Windows run using MinGW GNU Make, uv 0.12.18, CPython 3.12.14, Node 24.15.0, npm 11.17.0 and Docker Postgres 17 Alpine. The upstream repository was empty. The supplied plan and repository copy have identical SHA-256 hashes.

| Check | Observed |
| --- | --- |
| setup, migrate, seed-demo, schema | Successful. Four 1,000-row files and four matching manifests. |
| make test | Ruff checks and formatting, mypy and TypeScript passed. 11 pytest passed in 2.02 s and one Vitest passed. Starlette warned that TestClient support for httpx is deprecated. |
| Database integration | Readiness and simulated outage tested. Two real connections verified lock skipping, rollback and one completion per probe. |
| Next production build | Compiled and generated three static pages including framework routes. |
| make e2e | Two Chromium tests passed at 375 and 1280 px in 14.1 s. First launch overlapped npm ci and failed. Sequential rerun passed. |
| make dev | WEB_PORT=3018 because 3000 was busy. Library content matched, readiness returned true and one inserted probe completed. Stopped the app and database afterward. |
| Dependency scans | npm audit found zero vulnerabilities. pip-audit reported no known vulnerabilities, excluding the local editable engine. |
| Remote checks | GitHub Actions, Linux execution and Gitleaks unverified. No push or deployment. |

These checks establish fixture generation and scaffold behavior only. No experiment, calibration, inference benchmark or user study was run.

## M1 acceptance before advancing

1. Establish authenticated workspace isolation, schema migrations, scoped roles and cross-tenant denial tests.
2. Create and lock a versioned plan with the fields in section 5.2. Test immutability, plan hashing, version conflicts and retrospective edits.
3. Implement fixed-horizon binary and continuous power with explicit units, allocation, rounding and duration. Verify against pinned reference oracles and invalid-input cases.
4. Establish durable import scaffolding with scoped idempotency, leases and retry tests. No CSV analysis until M2.

Owner decisions for the next session include the identity provider and local test configuration, source distribution terms and whether any external dataset has documented permissions. Continue synthetic-only until explicit approval.

## M1
13 pytest checks passed, including scope rejection, revision conflict and binary and continuous reference sizes. TypeScript passed. Local random browser credentials, one owner per workspace and a restricted PostgreSQL application role are implemented. External OIDC configuration remains untested. Power returned 14,751 per arm and 37 days for the section 6 example.

## M2
15 pytest checks passed. Verified synthetic multipart preview, alias mapping, idempotent confirmation, altered attestation rejection, missingness, SRM, exact duplicates, conflict, malformed dates and missing provenance. Uploaded data remains exploratory because a CSV cannot prove pre-registration.

## M3
21 pytest checks passed. Numerical checks compared pooled z, Newcombe and Welch with reference libraries at absolute tolerance 1e-10. All four 10,000-trial scenarios met the declared gates in evals/results/calibration.md. The primary engine uses one required checkout-error guardrail, so the family size is one.

## M4
29 pytest, 1 Vitest and 3 Playwright tests passed. An import cleanup initially removed a shared fixture registration and caused nine setup errors. Restoring explicit pytest registration fixed the full run. Chromium completed calculation, plan lock, queued synthetic analysis, review, download, blocked SRM and deletion. API tests verified tenant denial and eight simulation cases. No production or human-use claim.

## M5
34 pytest and one Vitest test passed. Calibration ran 500 replications per scenario, with 93.8% to 96.6% empirical interval coverage. See evals/results/advanced.json. The separate synthetic policy benchmark used 12,000/4,000/4,000 units with 200 test bootstraps. T-learner PEHE 0.04949. No authorized external benchmark. The deterministic evidence guide rejects unsupported prompts. Fifty adversarial variations exercise abstention, not a human-rated generative model study.

