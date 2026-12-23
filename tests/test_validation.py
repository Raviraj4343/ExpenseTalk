from datetime import date
from decimal import Decimal

import pytest

from backend.services.validation import validate_amount, validate_category, validate_date


# pytest runs every function whose name starts with test_ (like test("...", () => {}) in Jest)
def test_amount_accepts_positive_number():
    assert validate_amount("99.50") == Decimal("99.50")  # plain assert, like expect(a).toBe(b)


def test_amount_keeps_float_exact():
    assert validate_amount(0.1) == Decimal("0.1")


@pytest.mark.parametrize("bad", [-5, 0, "abc", None])  # runs this test once per value
def test_amount_rejects_bad_values(bad):
    with pytest.raises(ValueError):  # passes only if ValueError happens inside the block
        validate_amount(bad)


def test_category_is_cleaned_up():
    assert validate_category(" Food ") == "food"


def test_category_rejects_unknown():
    with pytest.raises(ValueError, match="pizza"):  # match= checks the error message too
        validate_category("pizza")


def test_date_parses_iso_text():
    assert validate_date("2026-12-18") == date(2026, 12, 18)


@pytest.mark.parametrize("bad", ["2026-13-40", "2026-02-30", "18/12/2026", "yesterday"])
def test_date_rejects_bad_values(bad):
    with pytest.raises(ValueError):
        validate_date(bad)
