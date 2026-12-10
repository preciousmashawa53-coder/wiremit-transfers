from decimal import Decimal
from pathlib import Path
from typing import Optional

import psycopg
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from app.db import get_connection
from app.fees import calculate_fee

app = FastAPI(title="Wiremit Transfers API")

STATIC_DIR = Path(__file__).parent / "static"
STATUSES = {"PENDING", "PAID", "FAILED", "CANCELLED"}
MIN_AMOUNT = Decimal("10")
MAX_AMOUNT = Decimal("1000")


class TransferCreate(BaseModel):
    customerId: int
    recipientId: int
    amount: Decimal


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    messages = [
        f"{'.'.join(str(part) for part in error['loc'][1:])}: {error['msg']}"
        for error in exc.errors()
    ]
    return JSONResponse(status_code=400, content={"detail": messages})


def to_json(row):
    return {
        "id": row["id"],
        "customerId": row["customer_id"],
        "recipientId": row["recipient_id"],
        "amount": str(row["amount"]),
        "fee": str(row["fee"]),
        "total": str(row["total"]),
        "status": row["status"],
        "createdAt": row["created_at"].isoformat(),
    }


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
    except psycopg.Error:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "detail": "Database is unreachable"},
        )
    return {"status": "ok"}


@app.get("/transfers/{transfer_id}")
def get_transfer(transfer_id: int):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM transfers WHERE id = %s", (transfer_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Transfer not found")
    return to_json(row)


@app.get("/customers/{customer_id}/transfers")
def list_customer_transfers(customer_id: int, status: Optional[str] = None):
    if status is not None:
        status = status.upper()
        if status not in STATUSES:
            raise HTTPException(
                status_code=400,
                detail="status must be one of PENDING, PAID, FAILED, CANCELLED",
            )

    with get_connection() as conn:
        customer = conn.execute(
            "SELECT id FROM customers WHERE id = %s", (customer_id,)
        ).fetchone()
        if customer is None:
            raise HTTPException(status_code=404, detail="Customer not found")

        sql = "SELECT * FROM transfers WHERE customer_id = %s"
        params = [customer_id]
        if status is not None:
            sql += " AND status = %s"
            params.append(status)
        sql += " ORDER BY created_at DESC, id DESC"
        rows = conn.execute(sql, params).fetchall()

    return [to_json(row) for row in rows]


@app.post("/transfers", status_code=201)
def create_transfer(body: TransferCreate):
    if not (MIN_AMOUNT <= body.amount <= MAX_AMOUNT):
        raise HTTPException(status_code=400, detail="amount must be between 10 and 1000")
    if body.amount != body.amount.quantize(Decimal("0.01")):
        raise HTTPException(status_code=400, detail="amount can have at most 2 decimal places")

    with get_connection() as conn:
        customer = conn.execute(
            "SELECT id FROM customers WHERE id = %s", (body.customerId,)
        ).fetchone()
        if customer is None:
            raise HTTPException(
                status_code=400, detail=f"Customer {body.customerId} does not exist"
            )

        recipient = conn.execute(
            "SELECT id FROM recipients WHERE id = %s AND customer_id = %s",
            (body.recipientId, body.customerId),
        ).fetchone()
        if recipient is None:
            raise HTTPException(
                status_code=400,
                detail=f"Recipient {body.recipientId} does not belong to customer {body.customerId}",
            )

        fee = calculate_fee(body.amount)
        total = body.amount + fee
        row = conn.execute(
            """
            INSERT INTO transfers (customer_id, recipient_id, amount, fee, total)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING *
            """,
            (body.customerId, body.recipientId, body.amount, fee, total),
        ).fetchone()

    return to_json(row)


@app.patch("/transfers/{transfer_id}/cancel")
def cancel_transfer(transfer_id: int):
    with get_connection() as conn:
        row = conn.execute(
            """
            UPDATE transfers SET status = 'CANCELLED'
            WHERE id = %s AND status = 'PENDING'
            RETURNING *
            """,
            (transfer_id,),
        ).fetchone()

        if row is None:
            existing = conn.execute(
                "SELECT status FROM transfers WHERE id = %s", (transfer_id,)
            ).fetchone()
            if existing is None:
                raise HTTPException(status_code=404, detail="Transfer not found")
            raise HTTPException(
                status_code=409,
                detail=f"Only PENDING transfers can be cancelled (this one is {existing['status']})",
            )

    return to_json(row)