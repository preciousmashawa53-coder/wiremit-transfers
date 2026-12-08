from decimal import Decimal, ROUND_HALF_UP

FEE_RATE = Decimal("0.03")   # 3%
MIN_FEE = Decimal("2.00")    # minimum fee in USD
CENT = Decimal("0.01")       # round to cents


def calculate_fee(amount) -> Decimal:
    amount = Decimal(str(amount))
    fee = amount * FEE_RATE
    if fee < MIN_FEE:
        fee = MIN_FEE
    return fee.quantize(CENT, rounding=ROUND_HALF_UP)