# ADR 018: Use PostgreSQL with synchronous SQLAlchemy and Alembic

**Status:** Accepted (2026-12-10). Amended 2026-12-11.

## Context

Several API processes need to share durable data. The template needs a clear transaction rule and a safe way to change
the schema while a previous release is still serving requests.

## Decision

- Store data in PostgreSQL. Access it with SQLAlchemy 2 and the Psycopg 3 driver.
- Use synchronous sessions in `def` handlers, with one session per request.
- The service commits. Repositories query and may flush, but never commit.
- Run Alembic migrations once per release, before the new replicas start.
- Limit `/ready` to a connectivity check.

## Rationale

**PostgreSQL and Psycopg.** PostgreSQL handles concurrent writers from several replicas and runs most schema changes
inside a transaction, so a failed migration rolls back. Psycopg 3 works with both synchronous and asynchronous
SQLAlchemy, which keeps the driver the same if the access style changes. Its binary wheel includes libpq, so the image
needs no build tools.

**Synchronous access.** Plain calls are easier to write, debug and test, and an accidental blocking call cannot stall
the event loop. FastAPI runs `def` handlers in worker threads. Async access would let one process hold more waiting
requests, but it would not let more queries run at once: the connection pool sets that limit.

**Commit in the service.** Only the service knows when a use case that spans repositories is complete. FastAPI caches
`SessionDep` within a request, so a service provider that also takes `SessionDep` receives the same session as its
repositories. The service can then commit all their work together.

The session provider does not commit. By default, code after a dependency's `yield` runs after the response is sent. A
commit there could fail once the client has already been told that the write succeeded.

## Alternatives

- **Async SQLAlchemy:** worth its extra rules if requests also wait on slow external calls. It needs `await` through
  every layer and care with lazy loading.
- **SQLite:** simplest to run, but it allows one writer at a time and does not suit replicas on separate hosts.
- **MySQL:** a capable server, but schema changes commit implicitly, so a failed migration can stay half applied.
- **Commit in repositories:** a later failure in the same use case would leave a partial update.
- **Migrate when the application starts:** replicas would race to migrate, and the runtime user would need rights to
  change the schema.

## Consequences

**Capacity.** Each process has 40 worker threads by default, but SQLAlchemy's default pool allows 5 connections plus
10 overflow. A read keeps its connection from its first query until the response is sent. The sixteenth concurrent
database request therefore waits up to 5 seconds for a connection, then fails. Waiting requests also occupy worker
threads, which can delay every other `def` handler. `/health` is `async def`, so it needs neither a thread nor a
connection. `/ready` needs both and can fail under saturation. Size the pool, threads and replicas together, and keep
the total number of connections below the server's limit. Reconsider async access if threads run out while connections
are free.

**Timeouts.** Waiting for a pooled connection and opening a new one are each limited to 5 seconds, so requests fail fast
when the database is unreachable. Neither limit stops a query that is already running. Set `statement_timeout` on the
runtime database role, for example `ALTER ROLE api SET statement_timeout = '10s'`. Setting it on the role leaves
migrations, which run as another role, free to take longer.

**Transactions.** The template has no write use case yet: every todo endpoint is read-only. The first write should
inject the session into its service as described above and add a test that a failed use case leaves no partial update.
Reads need no commit, and closing the session rolls back unfinished work.

**Releases.** During a rollout, old and new code use the same schema. Use expand and contract migrations: add what the
new code needs, deploy it, then remove what is unused in a later release.

**Readiness.** `/ready` runs `SELECT 1`, so it stays healthy when the schema is missing or outdated. The release
process must make sure the migration succeeds before new replicas start.

See the [structure standard](../standards/structure.md) for the transaction rules.
