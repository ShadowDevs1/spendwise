"""Money helpers. All money is Decimal, never float (D3, SR-5, T11).

Rounding is ROUND_HALF_UP to 2 places. No currency conversion anywhere (D4, BR-13).
"""
from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal

TWO_PLACES = Decimal("0.01")
MIN_AMOUNT = Decimal("0.01")
MAX_AMOUNT = Decimal("99999999.99")  # T2, BR-17

# T11: symbol or code placed before the amount. Display only.
CURRENCY_PREFIX = {
    "PKR": "Rs ",
    "USD": "$",
    "EUR": "€",
    "GBP": "£",
    "AED": "AED ",
    "SAR": "SAR ",
}


def to_decimal(value) -> Decimal:
    """Convert int/str/Decimal to Decimal. Floats are rejected on purpose."""
    if isinstance(value, float):
        raise TypeError("Money must not be a float; use Decimal or str.")
    return value if isinstance(value, Decimal) else Decimal(str(value))


def quantize_money(value) -> Decimal:
    """Round to exactly 2 decimals using ROUND_HALF_UP."""
    return to_decimal(value).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def format_money(value, currency: str = "PKR") -> str:
    """Format like 'Rs 12,500.00' or '-Rs 1,250.00' (sign before symbol)."""
    if currency not in CURRENCY_PREFIX:
        raise ValueError(f"Unsupported currency: {currency}")
    amount = quantize_money(value)
    sign = "-" if amount < 0 else ""
    return f"{sign}{CURRENCY_PREFIX[currency]}{abs(amount):,.2f}"


def percent_down(part, whole) -> int:
    """Whole-number percentage rounded DOWN (T10): 99.99 of 100 shows 99%, not 100%."""
    whole = to_decimal(whole)
    if whole <= 0:
        return 0
    pct = (to_decimal(part) * 100 / whole).quantize(Decimal("1"), rounding=ROUND_DOWN)
    return int(pct)
