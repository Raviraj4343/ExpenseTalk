from decimal import Decimal, InvalidOperation


def validate_amount(amount):
    """Return amount as a Decimal, or raise ValueError with a clear message."""
    try:
        value = Decimal(str(amount))  # str() first, so 0.1 stays exactly 0.1
    except InvalidOperation:  # Decimal("abc") fails with this, not ValueError
        raise ValueError(f"amount must be a number, got {amount!r}")
    if not value.is_finite() or value <= 0:  # is_finite() rejects "NaN" and "Infinity"
        raise ValueError(f"amount must be more than 0, got {amount!r}")  # like throw new Error()
    return value
