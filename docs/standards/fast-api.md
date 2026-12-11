# FastAPI wiring

Register feature routers in `app.core.router.api_router`. The app mounts that router with the configured API prefix and
mounts the infrastructure health router separately.

## Dependency providers

Define each feature's provider functions and `Annotated[..., Depends(...)]` aliases in `dependencies.py`. A route takes
the service alias. The service provider takes the repository alias, and the repository provider takes the shared session
alias. See [the todos providers](../../src/app/todos/dependencies.py) and [ADR
013](../adrs/013-dependency_injection.md).

```python
def get_todo_service(repository: TodoRepositoryDep) -> TodoService:
    return TodoService(repository)


TodoServiceDep = Annotated[TodoService, Depends(get_todo_service)]
```

Services and repositories use plain constructor arguments. Keep FastAPI types in the router and provider modules.

FastAPI caches `SessionDep` within a request. A service that commits takes the session next to its repositories, and
they all share one transaction.

## Resource lifecycle

Initialize shared resources in the app lifespan, attach them to `app.state`, and release them at shutdown. Use a yield
dependency to acquire and release request-scoped resources. See [the database engine and session
provider](../../src/app/core/database.py).

Limit a yield dependency to opening and closing its resource. Commit in the service: cleanup runs after the response is
sent, so a commit that fails there would follow a success response.

## Handlers

Declare handlers that query the database with `def`. See [sync and async](python.md#sync-and-async).

List each feature-specific error in the route's `responses`, so OpenAPI matches what clients receive.
