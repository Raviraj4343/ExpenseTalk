from decimal import Decimal, InvalidOperation

# The ONE list of allowed categories. The AI tools will use it too (as an enum).
CATEGORIES = ("food", "transport", "shopping", "bills", "health", "entertainment", "other")


def validate_amount(amount):
    """Return amount as a Decimal, or raise ValueError with a clear message."""
    try:
        value = Decimal(str(amount))  # str() first, so 0.1 stays exactly 0.1
    except InvalidOperation:  # Decimal("abc") fails with this, not ValueError
        raise ValueError(f"amount must be a number, got {amount!r}")
    if not value.is_finite() or value <= 0:  # is_finite() rejects "NaN" and "Infinity"
        raise ValueError(f"amount must be more than 0, got {amount!r}")  # like throw new Error()
    return value


def validate_category(category):
    """Return the category cleaned up ("Food " -> "food"), or raise ValueError."""
    value = str(category).strip().lower()  # like String(x).trim().toLowerCase() in JS
    if value not in CATEGORIES:  # like !CATEGORIES.includes(value)
        raise ValueError(f"category must be one of {', '.join(CATEGORIES)}; got {category!r}")
    return value
