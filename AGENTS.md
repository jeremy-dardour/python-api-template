# Python API template

FastAPI, PostgreSQL, SQLAlchemy and Alembic. This repository is public: never commit secrets or personal information.

## Read before changing

| Change | Standard |
| --- | --- |
| Any Python code | [python.md](docs/standards/python.md) |
| Features, imports between modules, transactions | [structure.md](docs/standards/structure.md) |
| Routes, dependency providers, startup resources | [fast-api.md](docs/standards/fast-api.md) |
| Response or error formats | [api-response-structure.md](docs/standards/api-response-structure.md) |
| Behavior or tests | [testing.md](docs/standards/testing.md) |
| Commits | [commit-format.md](docs/standards/commit-format.md) |

## Verify

- Run `just check-all` and `just test` after code changes. `just test-unit` runs without Docker.
- Run `just test-image` after changing the Dockerfile, Compose files, dependencies, settings, or database connection and
  startup code.
- Pre-commit hooks run on every commit. Fix what they report; never use `--no-verify`.
- Report any check you could not run.

## Decisions and records

- Propose a new kind of feature file before adding it. Update [structure.md](docs/standards/structure.md) and
  [check_structure.py](scripts/check_structure.py) together.
- Add a rule to a standard when the same review comment comes up twice, or when a new choice emerges and a pattern is
  decided. Explain why in the standard. Create a new standard only when no existing one covers the topic.
- Enforce a rule in lint when a tool can check it without false alarms. Prefer an existing Ruff or basedpyright rule
  over a custom script, and keep the written rule only if its reason helps someone fix the error.
- Record decisions with real tradeoffs in [docs/adrs/](docs/adrs/decisions.md). Session logs live in
  [docs/sessions/](docs/sessions/).
