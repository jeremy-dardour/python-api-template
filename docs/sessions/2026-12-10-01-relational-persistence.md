# Relational persistence and feature boundaries

Updated [PR #19](https://github.com/jeremy-dardour/python-api-template/pull/19) with production configuration, migrated
database readiness, and API error contract fixes. Added the business feature structure checker and documented the
repository and transaction boundaries. See [ADR 018](../adrs/018-relational-persistence.md) and [ADR
019](../adrs/019-business-feature-layers.md).

Moved agent guidance to [AGENTS.md](../../AGENTS.md) and established dated logs for completed sessions.

## Verification

- All four GitHub Actions jobs passed at `cdfc1f7`, including the PostgreSQL release-image test.
- `just check-all` and `just test` passed locally with the feature checker and structure documentation in place. The
  suite passed 46 tests.

## Remaining work

Hosted CI will verify the structure checker and documentation changes after the updated branch is pushed.
