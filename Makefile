.PHONY: setup env migrate seed-demo dev test schema e2e
env:
	uv run --no-project --python 3.12 infra/env.py
setup: env
	uv sync --locked
	docker compose up -d --wait
	npm --prefix apps/web ci
migrate:
	uv run --locked alembic upgrade head
seed-demo:
	uv run --locked python -m evals.scripts.seed
dev:
	uv run --locked python -m infra.dev
schema:
	uv run --locked python -m infra.schema
	npm --prefix apps/web run schema
test:
	uv run --locked ruff check .
	uv run --locked ruff format --check .
	uv run --locked mypy --check-untyped-defs services infra evals
	uv run --locked pytest -q
	npm --prefix apps/web run lint
	npm --prefix apps/web test
e2e:
	npm --prefix apps/web run e2e
.PHONY: eval-stats
eval-stats:
	uv run --locked python -m evals.scripts.calibrate
	uv run --locked python -m evals.scripts.stress
.PHONY: eval-uplift eval-advanced
eval-uplift:
	uv run --locked python -m packages.uplift.benchmark
eval-advanced:
	uv run --locked python -m evals.scripts.advanced

