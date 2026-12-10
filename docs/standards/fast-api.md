# FastAPI wiring

Register feature routers in `app.core.router.api_router`. The app mounts that router with the configured API prefix and mounts the infrastructure health router separately.

## Dependency providers

Define each feature's provider functions and `Annotated[..., Depends(...)]` aliases in `dependencies.py`. A route takes the service alias. The service provider takes the repository alias, and the repository provider takes the shared session alias. See [the todos providers](../../src/app/todos/dependencies.py) and [ADR 013](../adrs/013-dependency_injection.md).

Services and repositories use plain constructor arguments. Keep FastAPI types in the router and provider modules.

## Resource lifecycle

Initialize shared resources in the app lifespan, attach them to `app.state`, and release them at shutdown. Use a yield dependency to acquire and release request-scoped resources. See [the database engine and session provider](../../src/app/core/database.py).
