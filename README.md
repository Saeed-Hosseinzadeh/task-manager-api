# Task Manager API

[![CI](https://github.com/Saeed-Hosseinzadeh/task-manager-api/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Saeed-Hosseinzadeh/task-manager-api/actions/workflows/ci.yml)

A FastAPI backend for managing private task lists. Give a task a priority and a deadline, filter your list, and mark work complete. Every read and write is scoped to the signed-in account.

**Python 3.11 · FastAPI · SQLAlchemy 2 · PostgreSQL · Alembic**

## Demo — one task, two accounts

An editor schedules a release review for 12:30 at UTC+03:30. The API returns the deadline in UTC. A second account tries the same task URL, then the editor completes the review and finds it in the filtered list.

| Actor | Request | Observed result |
| --- | --- | --- |
| Editor | `POST /tasks/` | `201` · **Review release notes**, priority 4, due at `09:00Z` |
| Reviewer | `GET /tasks/1` | `404` · The other account cannot see the editor’s task |
| Editor | `PUT /tasks/1` with `{"is_completed": true}` | `200` · The task is complete |
| Editor | `GET /tasks/?completed=true&priority=4` | `200` · The list contains the review |

**Replay the demo** from the repository root with Python 3.11. The walkthrough calls the real FastAPI routes through a test client. It creates two accounts in an in-memory SQLite database and prints the results without exposing tokens. Docker and a running server are optional for this walkthrough.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
$env:DATABASE_URL = "sqlite:///:memory:"
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
python -m pytest -o addopts= -q -s tests/test_portfolio_demo.py
```

On Linux or macOS, use `python3.11 -m venv .venv` and `. .venv/bin/activate`. Set the two variables with `export DATABASE_URL='sqlite:///:memory:'` and `export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"`, then run the same pip and pytest commands. Use a fresh shell for the Docker or PostgreSQL setup so these demo settings stay isolated.

[Walkthrough source](tests/test_portfolio_demo.py) · [Run the PostgreSQL stack with Docker Compose](docs/development.md#start-with-docker-compose) · [Try requests against a running server](test.http)

## Engineering decisions

| Decision | Where to inspect it |
| --- | --- |
| Include the owner ID in task lookups, so guessing another account’s task ID returns the same response as a missing task. | [Task service](app/services/task_service.py) |
| Normalize new deadlines to UTC while preserving legacy timestamps whose time zone is unknown. | [Migration policy](docs/development.md#migration-and-timestamp-policy) |
| Bound list requests to 100 items and break sort ties by ID for repeatable pages on an unchanged dataset. | [Task endpoints](app/routers/tasks.py) |
| Exercise API behavior on SQLite and run the actual migrations against PostgreSQL 14 and 15 in CI. | [Build and test workflow](.github/workflows/ci.yml) |

## Explore the project

- [API reference and authentication](docs/development.md#api-and-authentication) — request bodies, filters, status codes, and refresh-token behavior.
- [Architecture and data model](docs/development.md#architecture) — follow a request from router to service to database.
- [Developer guide](docs/development.md) — setup, configuration, migration precautions, quality checks, and contributing.
- [MIT license](LICENSE)
