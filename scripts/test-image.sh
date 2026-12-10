#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
compose=(docker compose -f compose.yaml -f compose.test.yaml -p "python-api-test-$$")
trap '"${compose[@]}" down -v --rmi local' EXIT

"${compose[@]}" build api
"${compose[@]}" up -d --wait db
"${compose[@]}" run --rm api .venv/bin/alembic upgrade head
"${compose[@]}" run --rm api .venv/bin/alembic check
"${compose[@]}" up -d --wait api
"${compose[@]}" exec -T api .venv/bin/python - <<'PY'
import json
from urllib.error import HTTPError
from urllib.request import urlopen

with urlopen("http://localhost:8000/ready", timeout=3) as response:
    assert response.status == 200
for path in ("/docs", "/redoc", "/openapi.json"):
    try:
        urlopen("http://localhost:8000" + path, timeout=3).close()
    except HTTPError as error:
        assert error.code == 404
    else:
        raise AssertionError(f"Production image exposed {path}")
with urlopen("http://localhost:8000/api/v1/todos", timeout=3) as response:
    todos = json.load(response)
assert todos == [], "Migrations must leave the database empty"
PY
for attempt in 1 2; do
    "${compose[@]}" run --rm -v "$PWD/seeders:/seeds:ro" api .venv/bin/python /seeds/todos.py
done
"${compose[@]}" exec -T api .venv/bin/python - <<'PY'
import json
from urllib.request import urlopen

with urlopen("http://localhost:8000/api/v1/todos", timeout=3) as response:
    todos = json.load(response)
assert len(todos) == 3, "Running the sample seeder twice must leave three rows"
with urlopen(f"http://localhost:8000/api/v1/todos/{todos[0]['id']}", timeout=3) as response:
    assert json.load(response) == todos[0]
PY
