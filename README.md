# Wiremit Transfers Service

First version of the Wiremit transfers service: customers send USD to saved recipients.
Built with Python 3.12, FastAPI, PostgreSQL 17 and Docker.

## How to start it

You need Docker. Then:

    cp .env.example .env
    docker compose up --build

- API: http://localhost:8000
- Interactive docs (try every endpoint in the browser): http://localhost:8000/docs
- On first start the database loads db/schema.sql and db/seed.sql automatically.
- To start again with fresh sample data: `docker compose down -v`, then `docker compose up --build`.

## How to run the tests

With the app running, in a second terminal:

    docker compose exec api python -m pytest -v

GitHub Actions also runs all tests on every push (.github/workflows/ci.yml): once against a PostgreSQL service, and once inside Docker Compose.

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| GET | /health | `{"status":"ok"}`, or 503 if the database is unreachable |
| POST | /transfers | Body `{"customerId", "recipientId", "amount"}`; returns 201, or 400 with a message |
| GET | /transfers/{id} | One transfer, or 404 |
| GET | /customers/{id}/transfers | Newest first; optional `?status=PENDING` |
| PATCH | /transfers/{id}/cancel | Cancels a PENDING transfer; 409 otherwise |

Example:

    curl -X POST localhost:8000/transfers -H "Content-Type: application/json" \
      -d '{"customerId": 1, "recipientId": 1, "amount": 100}'

## Report queries

    docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f /queries.sql'

## Assumptions

- Fee = 3% of the amount, minimum USD 2.00, rounded half-up to cents. Amounts may have at most 2 decimals.
- An unknown customer or a recipient of another customer in POST /transfers is invalid input, so it returns 400.
- Report (b) leaves out FAILED and CANCELLED transfers, because no money moved and no fee was earned. "This month" is the calendar month in the database time zone (UTC).
- Sample-data dates are relative to now, so the reports show sensible results on any day.
- Money is returned as text ("103.00") so no cents are lost to floating-point rounding.
- Version 1 has no login; every caller can see every customer.

## What I would do next

- Add authentication so customers can only see and cancel their own transfers.
- Add a status-history table to record who changed a transfer's status and when.
- Accept an idempotency key on POST /transfers so a double-click cannot send money twice.
- Use database migrations (Alembic) instead of init scripts, and a separate test database.
- Add pagination to the list endpoint and a database connection pool.# wiremit-transfers
Transfers service – Wiremit Graduate Trainee practical
