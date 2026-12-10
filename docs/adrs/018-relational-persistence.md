# 018. Relational persistence

Use PostgreSQL, synchronous SQLAlchemy and Alembic. Each database-backed request gets one session from a shared engine.
Repositories in a use case share that session, and closing it releases its resources. The service chooses the atomic
boundary; repositories execute queries and may flush. Reads require no commit.

Use synchronous FastAPI handlers for blocking database work. FastAPI runs them in a worker thread, keeping the event
loop available. This keeps the example straightforward. Worker threads and database connections are finite; reassess
async access if profiling shows concurrency is limited by threads waiting on I/O.

Run migrations once per release before starting replicas. The first migration preserves existing CSV IDs and display
order. Liveness checks the process; readiness checks that the migrated table can serve queries. Reassess the readiness
query when the minimum serving schema changes.
