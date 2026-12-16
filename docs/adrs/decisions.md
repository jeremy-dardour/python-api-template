# Decisions

Each record explains one architectural choice. Current rules live in the [standards](../standards/). Start a new record
from the [template](adr_template.md). Numbers are never reused, so gaps are expected.

| ADR | Decision | Status | Date |
|---|---|---|---|
| [001](001-toolchain.md) | uv, just, Ruff and prek toolchain | Amended 2026-12-11 | 2026-06-05 |
| [003](003-application_structure.md) | Group by technical layer | Superseded by 010 | 2026-06-05 |
| [004](004-api_framework.md) | FastAPI for the HTTP API | Accepted | 2026-06-05 |
| [008](008-type_checker.md) | basedpyright for type checking | Accepted | 2026-06-09 |
| [010](010-application_structure_feature_based.md) | Group code by feature | Accepted | 2026-06-13 |
| [011](011-testing_framework.md) | HTTP tests against real PostgreSQL | Amended 2026-12-11 | 2026-06-13 |
| [012](012-continuous_integration.md) | Pull request checks on GitHub Actions | Amended 2026-12-11 | 2026-06-13 |
| [013](013-dependency_injection.md) | Dependency wiring with provider functions | Accepted | 2026-06-13 |
| [014](014-app_configuration.md) | Typed settings with pydantic-settings | Amended 2026-12-11 | 2026-06-13 |
| [015](015-response_structure.md) | Bare successes, Problem Details errors | Amended 2026-12-11 | 2026-06-16 |
| [016](016-structured_logging.md) | Structured logs correlated by request ID | Amended 2026-12-11 | 2026-06-22 |
| [017](017-containerization.md) | Non-root production image | Amended 2026-12-11 | 2026-06-22 |
| [018](018-relational-persistence.md) | PostgreSQL, sync SQLAlchemy, Alembic | Amended 2026-12-11 | 2026-12-10 |
| [019](019-business-feature-layers.md) | Standard files in a feature | Amended 2026-12-11 | 2026-12-10 |
