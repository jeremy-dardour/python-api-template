# 018. Relational persistence

Accepted on December 10, 2026.

Todo queries need a durable data store that can be shared across API processes. PostgreSQL stores the data. SQLAlchemy maps typed models and opens a session per request. Synchronous route handlers execute blocking database calls in the FastAPI thread pool.

Alembic owns the schema history. Deployment runs migrations once before serving traffic. The first migration preserves existing CSV records, including IDs and display order. API tests apply the same migrations to temporary databases.
