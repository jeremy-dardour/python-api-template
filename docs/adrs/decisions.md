# Decisions

Architectural and tooling decisions are recorded as individual ADRs in [`adrs/`](.).

<table>
<tr>
<th>
#
</th>
<th>
Date
</th>
<th>
Decision
</th>
<th>
Summary
</th>
</tr>
<tr>
<td>
<a href="001-package_management.md">001</a>
</td>
<td>
2026-06-05
</td>
<td>
Package Management
</td>
<td>
uv
</td>
</tr>
<tr>
<td>
<a href="002-commit_format.md">002</a>
</td>
<td>
2026-06-05
</td>
<td>
Commit Format
</td>
<td>
Conventional Commits
</td>
</tr>
<tr>
<td>
<a href="003-application_structure.md">003</a>
</td>
<td>
2026-06-05
</td>
<td>
Application Structure
</td>
<td>
Layer-based (<code>routers/</code>, <code>services/</code>, <code>repositories/</code>, <code>schemas/</code>,
<code>models/</code>, <code>core/</code>)
</td>
</tr>
<tr>
<td>
<a href="004-api_framework.md">004</a>
</td>
<td>
2026-06-05
</td>
<td>
API Framework
</td>
<td>
FastAPI
</td>
</tr>
<tr>
<td>
<a href="005-package_layout.md">005</a>
</td>
<td>
2026-06-09
</td>
<td>
Package Layout
</td>
<td>
src/ layout
</td>
</tr>
<tr>
<td>
<a href="006-task_runner.md">006</a>
</td>
<td>
2026-06-09
</td>
<td>
Task Runner
</td>
<td>
just
</td>
</tr>
<tr>
<td>
<a href="007-linter_formatter.md">007</a>
</td>
<td>
2026-06-09
</td>
<td>
Linter and Formatter
</td>
<td>
Ruff
</td>
</tr>
<tr>
<td>
<a href="008-type_checker.md">008</a>
</td>
<td>
2026-06-09
</td>
<td>
Type Checker
</td>
<td>
basedpyright
</td>
</tr>
<tr>
<td>
<a href="009-pre_commit_hooks.md">009</a>
</td>
<td>
2026-06-09
</td>
<td>
Pre-commit Hooks
</td>
<td>
prek
</td>
</tr>
<tr>
<td>
<a href="010-application_structure_feature_based.md">010</a>
</td>
<td>
2026-06-13
</td>
<td>
Application Structure
</td>
<td>
Feature-based (vertical slices), supersedes 003
</td>
</tr>
<tr>
<td>
<a href="011-testing_framework.md">011</a>
</td>
<td>
2026-06-13
</td>
<td>
Testing Stack
</td>
<td>
pytest + pytest-asyncio + httpx
</td>
</tr>
<tr>
<td>
<a href="012-continuous_integration.md">012</a>
</td>
<td>
2026-06-13
</td>
<td>
Continuous Integration
</td>
<td>
GitHub Actions (lint, format, types, tests)
</td>
</tr>
<tr>
<td>
<a href="013-dependency_injection.md">013</a>
</td>
<td>
2026-06-13
</td>
<td>
Dependency Injection
</td>
<td>
Provider-function chain in <code>dependencies.py</code>; domain classes stay FastAPI-free
</td>
</tr>
<tr>
<td>
<a href="014-app_configuration.md">014</a>
</td>
<td>
2026-06-13
</td>
<td>
App Configuration
</td>
<td>
pydantic-settings with BaseSettings
</td>
</tr>
<tr>
<td>
<a href="015-response_structure.md">015</a>
</td>
<td>
2026-06-16
</td>
<td>
Response Structure
</td>
<td>
RFC 9457 errors, bare domain models for success, metadata in headers
</td>
</tr>
<tr>
<td>
<a href="016-structured_logging.md">016</a>
</td>
<td>
2026-06-22
</td>
<td>
Structured Logging
</td>
<td>
structlog, request_id via contextvars, clear-at-entry binding, finally-based access line
</td>
</tr>
<tr>
<td>
<a href="017-containerization.md">017</a>
</td>
<td>
2026-06-22
</td>
<td>
Containerization
</td>
<td>
python:3.13-slim, pinned uv, single stage, non-root, venv entrypoint, no in-image healthcheck
</td>
</tr>
<tr>
<td>
<a href="018-relational-persistence.md">018</a>
</td>
<td>
2026-12-10
</td>
<td>
Relational persistence
</td>
<td>
PostgreSQL, SQLAlchemy sessions, and versioned Alembic migrations
</td>
</tr>
<tr>
<td>
<a href="019-business-feature-layers.md">019</a>
</td>
<td>
2026-12-10
</td>
<td>
Standard feature layers
</td>
<td>
Predictable file roles per business feature and explicit dependency boundaries
</td>
</tr>
</table>
