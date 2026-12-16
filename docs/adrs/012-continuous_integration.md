# ADR 012: Run pull request checks on GitHub Actions

**Status:** Accepted (2026-06-13). Amended 2026-12-11.

## Context

Commit hooks can be skipped and never run on the server. A pull request needs a shared pass or fail signal.

## Decision

Use three GitHub Actions workflows that call the project's `just` recipes:

- **Checks** runs lint, formatting and type checks in parallel jobs on every pull request.
- **Tests** runs the suite with a coverage threshold on every pull request.
- **Release image** builds and exercises the container. It skips pull requests that only touch `docs/`, `tests/` or
  Markdown.

All three run on every push to `main`. Every job has a timeout of at most five minutes.

## Rationale

GitHub Actions runs where the repository is hosted. Separate jobs show which check failed. Listing the paths to skip,
instead of the paths to include, means a new source directory is tested by default.

## Alternatives

- **An external CI service:** adds an account and an integration, with no benefit for a repository hosted on GitHub.
- **One job for everything:** less setup repeated, but one combined result and a slower first failure.

## Consequences

In branch protection, require the lint, format, type and test jobs. When a path filter skips a whole workflow, GitHub
leaves its checks pending, so Tests runs on every pull request to stay required, at the cost of about half a minute on
documentation-only changes. Release image keeps its filter and is not required. To require it, move the filter to a
job condition, because a job skipped by a condition reports success.

Tests and Release image both need Docker. Only the coverage job can write to pull requests, for its comment.
