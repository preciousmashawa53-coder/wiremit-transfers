# Wiremit Transfers Service

First version of the Wiremit transfers service: customers send USD to saved recipients.
Built with Python 3.12, FastAPI, PostgreSQL 17, Docker, and a plain HTML/CSS/JavaScript web page.

## Where I chose to focus

I completed every task at a working level and chose to focus on **web**: a simple web page that uses the API to create, view and cancel transfers.

I chose web because it is where my strengths and interest are: I enjoy building what people actually see and use, and seeing the result straight away in the browser.

- **One page, no extra tools.** `app/static/index.html` is plain HTML, CSS and JavaScript, served by the API at `/`, so it starts with the same single command and needs no separate server.
- **Uses the real API.** The form calls `POST /transfers`, the table calls `GET /customers/{id}/transfers` with an optional status filter, the Cancel button calls `PATCH /transfers/{id}/cancel`, and the header calls `GET /health`.
- **Clear feedback.** Every API error message (wrong recipient, amount out of range, cancelling a non-PENDING transfer) is shown to the user in red; success is shown in green.
- **Safe display.** All values are written with `textContent`, never as raw HTML, so data from the server cannot inject code into the page.

The backend underneath is complete too: validation in both the API and the database, exact Decimal money, an atomic cancel, and 12 tests that CI runs on every push.

## How to start it

You need Docker. Then:

    cp .env.example .env
    docker compose up --build

- Web page: http://localhost:8000
- Interactive API docs: http://localhost:8000/docs
- On first start the database loads db/schema.sql and db/seed.sql automatically.
- To start again with fresh sample data: `docker compose down -v`, then `docker compose up --build`.

## How to run the tests

With the app running, in a second terminal:

    docker compose exec api python -m pytest -v

GitHub Actions also runs all tests on every push (.github/workflows/ci.yml): once against a PostgreSQL service, and once inside Docker Compose.

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| GET | / | The web page |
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
- Version 1 has no login; every caller can see every customer, so the web page asks for customer and recipient IDs.

## Not finished

All five tasks are complete. The web page is intentionally simple: it has no login and no list of saved recipients to pick from.

## What I would do next

- Add login so each customer sees only their own transfers, and let the web page pick recipients from a list instead of typing IDs.
- Make the page fully mobile-friendly and accessible (keyboard navigation, screen-reader labels for status changes).
- Add a status-history table to record who changed a transfer's status and when.
- Accept an idempotency key on POST /transfers so a double-click cannot send money twice.
- Use database migrations (Alembic) instead of init scripts, and a separate test database.