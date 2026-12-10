# Wiremit Transfers Service

First version of the Wiremit transfers service: customers send USD to saved recipients.
Built with Python 3.12, FastAPI, PostgreSQL 17 and Docker, with a simple web page on top.

## Where I chose to focus

I completed every task at a working level and chose to focus on the **backend**: a clean, well-validated API with thorough tests.

- **Validation at two levels.** The API returns clear 400 messages for bad input, and the database enforces the same rules with CHECK constraints and a composite foreign key, so a transfer can only use a recipient that belongs to the same customer, even if the API has a bug.
- **Exact money.** Amounts and fees use Decimal in Python and NUMERIC in PostgreSQL, rounded half-up to cents, and are returned as text so no cents are lost.
- **Safe cancel.** Cancelling is a single UPDATE that also checks the status is PENDING, so two requests at the same moment cannot both succeed.
- **Tests.** 12 tests cover the fee examples from the brief, the happy path, invalid input, not-found, the cancel rule and the web page. CI runs them on every push, directly and inside Docker Compose.

I chose backend because a transfers service is only trustworthy if its rules about money hold under every input, and the API and database are where those rules live.

### Also: a simple web page

I also built a small web page (`app/static/index.html`) that uses the API to create, view and cancel transfers. I like seeing the result of my work straight away, from the point of view of the person who will use it, and the page lets a reviewer check the whole flow without any extra tools.

- It is plain HTML, CSS and JavaScript, served by the API at `/`, so it starts with the same single command.
- It shows the API's own success and error messages, so the rules live in one place: the server.
- The Send and Cancel buttons are disabled while a request runs, so a double-click cannot send money twice.
- All values are written with `textContent`, never as raw HTML, so data from the server cannot inject code into the page.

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

All five tasks are complete. The web page is a simple extra: it has no login and no list of saved recipients to pick from.

## What I would do next

- Add authentication so customers can only see and cancel their own transfers.
- Accept an idempotency key on POST /transfers so a repeated request cannot send money twice.
- Add a status-history table to record who changed a transfer's status and when.
- Use database migrations (Alembic) instead of init scripts, and a separate test database.
- Add pagination to the list endpoint, and let the web page pick recipients from a list.