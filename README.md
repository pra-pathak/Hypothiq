# Hypothiq

From hypothesis to confident decisions.

A local, synthetic experimentation workbench. Design and lock a two-arm test, calculate sample sizes, simulate or import fictional assignments, inspect validity, review effects and guardrails, then record and export a human decision. No traffic changes or external AI calls.

## Start locally

Use a trusted machine with Git, uv, Docker Compose with Linux containers and Node 24 with npm 11. Start Docker. From the unzipped repository root run the following command.

```sh
uv run --no-project --python 3.12 infra/start.py
```

This installs locked dependencies, generates .env if missing, starts Postgres, applies Alembic migrations, seeds fictional CSVs and starts Next.js, FastAPI and the worker. Use --setup-only to omit the last step. Keep .env with the database volume. No global Python packages or Make required. Subsequent launches can use docker compose up -d --wait followed by uv run --locked python -m infra.dev.

Open [Hypothiq](http://127.0.0.1:3000) and [API readiness](http://127.0.0.1:8000/api/v1/health/ready). If port 3000 is occupied, set WEB_PORT before launch, for example `$env:WEB_PORT="3018"` in PowerShell. Use the printed 127.0.0.1 URL. Default database port 56437 can be changed with HYPOTHIQ_DB_PORT before first setup. The local browser uses a generated bearer key stored per origin. Clearing storage loses access. Use workspace settings to delete server data before clearing browser storage. Stop with Ctrl+C, then docker compose stop.

## Try it

1. Open the workspace. Keep the fictional defaults and calculate sample size. Inspect the power curve, approve and lock.
2. Run Benefit at 32,000 users with seed 42. Review validity before the interval and error bound. Record a rationale and export Markdown or CSV.
3. Run Allocation mismatch. Confirm that inference is withheld. See [the observed case](docs/decision_case_study.md).
4. Import one of the generated data/synthetic CSVs to exercise the preview. Files are synthetic only, small by design and below the default target. Use the larger simulator for a mature example.
5. Explore [method notes](http://127.0.0.1:3000/methods) and the [offline uplift benchmark](http://127.0.0.1:3000/uplift).

## Verify

Use GNU Make or mingw32-make on Windows. Run from a clean checkout with development servers stopped. On Linux use Playwright --with-deps if system libraries are missing.

```sh
make setup
make migrate
make seed-demo
make schema
make test
make eval-stats eval-advanced eval-uplift
npm --prefix apps/web run build
cd apps/web
npx playwright install chromium --only-shell
cd ../..
make e2e
uv run --locked python -m evals.scripts.load
```

Run tests and load checks against a dedicated local database with no outstanding jobs. Browser tests start temporary web/API servers on ports 3217 and 8217 and execute worker jobs. The optional walkthrough recording uses RECORD_DEMO=yes and Playwright FFmpeg. CI also checks generated contracts, audits dependencies and scans for secrets.

## Scope and handoff

See [verification and limitations](docs/evaluation_report.md), [master specification](docs/HYPOTHIQ_MASTER_PLAN.md), [agent instructions](AGENTS.md), [brief](docs/prd.md), [architecture](docs/architecture.md), [decisions](docs/adr/README.md), [statistics](docs/statistical_methodology.md), [permissions](docs/data_register.md) and [model card](docs/model_card.md).

This is a local evaluation build. Never expose the development credentials or use private data. Hosted deployment, external identity integration, real data rights, human studies and distribution terms remain owner matters.

[Owner handoff and acceptance exercises](docs/owner_handoff.md)

[Watch the synthetic walkthrough (MP4, 3 min 14 s)](docs/Hypothiq-demo.mp4)
