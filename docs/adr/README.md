# Architecture decisions

These decisions guide future milestones. Only the foundations described in the README run at M0.

| ID | Context and alternative | Decision | Consequence |
| --- | --- | --- | --- |
| 001 | Small teams may have exports without SDK access | Start with analysis of authorized exports | Require provenance. No live allocation service. |
| 002 | Exposure filtering can change the population | Compare B minus A for all eligible randomized users at a fixed horizon | Keep non-exposed users. Suppress interim winner signals. |
| 003 | UI calculations could drift between clients | Version pure Python methods with pinned reference tests | Consumers render typed results. Empty method registry until verified. |
| 004 | Editing a plan after seeing results breaks traceability | Freeze locked versions and snapshot membership instead of overwriting | Link each run to hashes. Mark retrospective revisions and invalidate on purge. |
| 005 | A positive estimate can hide faulty data or harm | Check validity, maturity and one-sided family-adjusted guardrails before benefit | Unknown checks withhold rollout advice. Humans record decisions. |
| 006 | No external source has documented usage rights | Generate fictional fixtures locally instead of downloading benchmarks | Reproduce by seed and checksum. No real-world impact claims. |
| 007 | In-process jobs can disappear on restart | Use PostgreSQL row locks and a separate worker instead of an extra broker | M0 completes empty probes atomically. Long tasks will require leases, retry limits and idempotent stages. |
| 008 | Online targeting could expose identities or leak outcomes | Isolate optional offline uplift experiments | Separate holdout units and evaluation truth from model inputs. No targeting exports. |
| 009 | Model output can invent numbers | Permit only optional scoped, read-only retrieval after deterministic reporting | Disable provider calls by default. Require evidence checks and abstention. |
| 010 | Repeated looks and correlated units invalidate ordinary independent tests | Defer sequential and cluster designs | Require separate estimands and calibration before support. |
| 011 | A local service already used port 55432. M0 has no tenant records. | Bind Docker Postgres to loopback 56437 and share one generated local role for probes | Replace with least-privilege roles before tenant work. Keep Compose at root for automatic .env discovery. |
| 012 | The full directory tree includes future work | Create modules when executable, retain the section 12.2 layout as the roadmap | No empty product endpoints, placeholder calculations, uplift package or evaluation commands before their milestones. |

## 013 · Local identity and storage
Unattended development cannot rely on owner credentials. Instead of a shared demo login, each loopback browser creates a random 256-bit bearer secret. Only a digest identifies its private space. Clearing browser storage loses access. APP_ENV=local must never be used on a public host. Other modes require configured RS256 OIDC tokens. PostgreSQL applies RLS under SET LOCAL ROLE. The local migration account remains privileged and unsuitable for production. Immutable JSONB records consolidate plan, diagnostic and result children. Composite keys protect parentage. The queue has five-minute leases, attempt fencing and three attempts for bounded local computation. No long-running remote training is allowed.

## 014 · Synthetic-only fallback and method scope
Unverified CSVs cannot prove experimental timing. Restrict uploads to explicitly fictional fixtures and label any eligible imported result exploratory. Keep the simulator, public fixture page and offline benchmark separate. A single checkout-error guardrail keeps the family size at one. Do not treat refund safety, multiple outcomes or retrospective evidence as verified. A deterministic question list avoids paid model requests and ungrounded numbers.

## 015 · Local release
External hosting and permissioned source data are unavailable. Use the tested local launcher, Postgres Compose service and recorded walkthrough. The app and worker assume restricted roles inside transactions. The local connection itself is privileged, so production needs separate managed credentials. Worker leases renew every minute. The development queue stores sanitized rows until atomic completion, which trades storage efficiency for a self-contained local deployment.
