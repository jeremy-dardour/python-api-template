# Application structure

## Feature directories

Each business resource has its own directory under `src/app/` with the layers it needs from the following table. A
feature without a database table, for example, has no `models.py`. Health follows the same layers. Liveness does not
open a session; readiness checks database connectivity.

<table>
<tr>
<th>
File
</th>
<th>
Responsibility
</th>
</tr>
<tr>
<td>
<code>router.py</code>
</td>
<td>
Declare HTTP endpoints, parse request parameters and call the injected service. Return the feature&#x27;s response
schemas.
</td>
</tr>
<tr>
<td>
<code>service.py</code>
</td>
<td>
Implement use cases, enforce business rules, coordinate repositories and map results to response schemas. Raise domain
exceptions for the shared HTTP handlers.
</td>
</tr>
<tr>
<td>
<code>repository.py</code>
</td>
<td>
Query and persist records through the injected SQLAlchemy session. Return mapped models or primitives.
</td>
</tr>
<tr>
<td>
<code>schemas.py</code>
</td>
<td>
Define Pydantic request and response models. Publish the fields callers may send or receive.
</td>
</tr>
<tr>
<td>
<code>models.py</code>
</td>
<td>
Define mapped database models, constraints and domain values shared by the feature.
</td>
</tr>
<tr>
<td>
<code>dependencies.py</code>
</td>
<td>
Wire the request session to the repository and the repository to the service using FastAPI dependency providers.
</td>
</tr>
</table>

A route calls a service, and a service calls one or more repositories. Repositories depend on their feature's models and
SQLAlchemy. Services, repositories and models are independent of FastAPI. Keep HTTP objects in routers and wiring, and
keep SQL in repositories. A service may use a SQLAlchemy `Session` to commit and `sqlalchemy.exc` to handle its errors.
An ORM model stays inside the API boundary.

## Transactions

A write use case owns one transaction. The service defines its boundary so all participating repositories can share the
same request session. Commit once when the complete operation succeeds and roll back if it fails. A repository may flush
to obtain generated values. Committing in a repository could leave a partial update if another repository fails later in
the same use case. Read-only operations need no explicit commit.

## Shared infrastructure

`core/database.py` owns the engine lifecycle, the session provider and the SQLAlchemy base. Closing a request's session
releases the connection and rolls back unfinished work. `core/config.py` owns application settings. `core/router.py`
registers feature routers, and `main.py` assembles the application.

See the [package layout decision](../adrs/005-package_layout.md), [feature structure
decision](../adrs/010-application_structure_feature_based.md), and [dependency injection
decision](../adrs/013-dependency_injection.md).

## Feature boundaries and typing

Fix types where the project defines them. Narrow dynamic framework values at the boundary before passing them to
callers. Keep casts local to the boundary and explain the invariant that makes each cast safe. Keep `reportAny` enabled
file-wide. When a framework typing gap requires a suppression, name the diagnostic and explain why it applies.

Annotate inputs and return values at every layer. HTTP schemas own the wire format. A service can explicitly map ORM
results to the declared response schema while the session is open. The repository owns persistence operations; the
service owns business decisions and the point at which the whole use case succeeds.

Keep business features independent. Share stable technical primitives through core. If several features must
collaborate, propose the orchestration boundary before adding a dependency. A feature may add `errors.py` for its domain
exceptions. Put feature queries in `repository.py`. Propose a new file role with a concrete responsibility and update
this standard and the structural lint rule together.

See [ADR 019](../adrs/019-business-feature-layers.md) for the tradeoff.
