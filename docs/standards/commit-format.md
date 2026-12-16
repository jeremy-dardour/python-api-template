# Commit Format

Conventional Commits.

## Structure

```
<type>(<scope>): <subject>

[optional body]

[optional footer]
```

## Types

| Type       | Use for                                         |
|------------|-------------------------------------------------|
| `feat`     | A capability or tool shipped by the template    |
| `fix`      | Bug fix                                         |
| `chore`    | Maintenance such as routine dependency updates  |
| `refactor` | Restructuring without behavior change           |
| `test`     | Adding or updating tests                        |
| `docs`     | Documentation only                              |
| `ci`       | CI/CD pipeline changes                          |

`build` is collapsed into `chore`.

## Scope

Optional. Component affected: `auth`, `logging`, `db`, `config`, etc. Omit for cross-cutting changes.

## Subject rules

- Imperative mood: "add rate limiting" not "added" or "adds"
- No period at the end
- 72 chars max
- Keep each commit scoped to one concern
- Omit co-author trailers

## Examples

```
feat(tooling): configure uv for the template
feat(logging): add structured JSON logging
fix(config): handle missing env vars at startup
ci: add GitHub Actions workflow
```
