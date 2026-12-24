---
name: write-pytest-service-tests
description: >-
  Load this skill when writing pytest tests for a Python service: unit and integration tests,
  fixtures, and what to mock versus run against a real dependency. Trigger on a test file created
  or modified.
disable-model-invocation: false
user-invocable: false
paths:
  - "**/test_*.py"
  - "**/*_test.py"
  - "**/tests/**"
  - "**/conftest.py"
compatibility: >-
  Requires Python 3.12+ and the `uv` package manager on PATH, plus network access to PyPI on first
  sync; `pytest`, `pytest-asyncio`, and `httpx` come from `uv sync`, not from a global install.
  Database-backed tests additionally need a reachable PostgreSQL instance dedicated to tests - an
  in-memory substitute will not do.
license: Apache-2.0
---

# Write pytest Tests for a Service

Framework: **pytest** with **pytest-asyncio** (`asyncio_mode = "auto"` in `pyproject.toml`), and
**pytest-cov** for the coverage command below

HTTP testing: `httpx.AsyncClient` (async, preferred) or FastAPI `TestClient` (sync)

Write service tests at the lowest tier that can show the behavior, with real PostgreSQL and mocked
external APIs. Done when each test asserts one behavior and the suite leaves no database state behind.

## Procedure

1. Choose the inputs and scenarios first (see Hands off to).
2. Put each test in `tests/unit/`, `tests/integration/`, or `tests/system/` by what it needs.
3. Mock every external dependency in a unit test, and only external APIs in an integration test,
   never PostgreSQL.
4. Roll back every database write after the test.
5. Run the new tests and the test files the change touches. The full suite and coverage wait for a
   request: without one, name the command and say it was not run. When coverage is requested, read
   the untested regions. Never add a test just to reach the floor.

## Rules

### Test structure

```
backend/
└── tests/
    ├── unit/         # Isolated — no I/O, mock all external dependencies
    ├── integration/  # Real database, mock only external APIs (LLM, payment)
    ├── system/       # Full-stack E2E — real infra, real HTTP
    └── conftest.py   # Shared fixtures: test DB, async client, mock factories
```

Test files mirror source structure, such as `test_<module>.py` for a unit test. Name each test function `test_<what>_<expected_behavior>`. One logical behavior per test.

### Unit tests: no I/O

```python
class TestOrderService:
    async def test_reserve_rejects_qty_above_stock(self) -> None:
        service = OrderService(stock={"A-1": 1})
        result = await service.reserve("A-1", qty=2)
        assert result.is_invalid
        assert "insufficient stock" in result.reason
```

### Integration tests: real database, never mocked

```python
@pytest.mark.integration  # the test runners select and exclude by this marker
class TestOrdersAPI:
    async def test_post_order_persists_row(
        self, async_client: AsyncClient, test_db: asyncpg.Connection
    ) -> None:
        response = await async_client.post("/orders", json={"sku": "A-1", "qty": 2})
        assert response.status_code == 201
        order_id = response.json()["order_id"]
        row = await test_db.fetchrow(
            "SELECT * FROM orders WHERE order_id = $1", order_id
        )
        assert (row["sku"], row["qty"]) == ("A-1", 2)
```

Each test that writes data must run in a transaction that rolls back after the test.

### Mocking rules

- Mock every external dependency (DB, HTTP, filesystem, time) in a unit test, so it runs fast and
  gives the same result on every machine
- Mock external HTTP services
- Do **not** mock PostgreSQL in integration tests: a mock cannot catch bad SQL, a constraint
  violation, or migration drift, which are this tier's main risks
- Use `unittest.mock` or `pytest-mock`

### Coverage floor

A floor for finding blind spots, not a goal. Below the number, look for the untested regions.
Reaching it proves nothing and is never a reason to add tests.

| Area                                  | Floor |
| ------------------------------------- | ----- |
| Python application package            | 80%   |
| Core business logic / domain services | 95%   |

```bash
uv run pytest --cov=app --cov-branch --cov-report=term-missing
```

Always pass `--cov-branch`: line coverage counts an `if` with no `else` as covered when only its true
side ran.

## Hands off to

This skill covers the **tooling** — runner, fixtures, mocking, coverage. It does not decide
_which_ inputs and cases a test should cover. Before writing the cases:

- Invoke the Skill tool with skill="ceh-testing:design-test-cases" to choose them. It supplies
  equivalence partitions, boundary values, decision tables, pairwise combinations, properties, and
  metamorphic relations — stack-agnostic technique that the sections above assume has already been
  applied.
