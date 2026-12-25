"""Investment product management. All monetary inputs are in pounds."""

from decimal import Decimal


def _pounds(value):
    """Normalise finite non-negative amounts without rounding fractions."""
    if type(value) not in (int, float, Decimal):
        return None
    amount = Decimal(str(value))
    if not amount.is_finite() or amount < 0:
        return None
    # A fraction of a penny is invalid. Ignore insignificant trailing zeros.
    _, digits, exponent = amount.as_tuple()
    if exponent < -2 and any(digits[exponent + 2:]):
        return None
    return amount


def catalogue_search(catalogue, query="", kind=None, minimum=0, maximum=None):
    """Copy matches in input order. Both price bounds are inclusive."""
    if not isinstance(query, str):
        raise TypeError("Expected a text query")
    if kind not in (None, "fund", "share", "bond"):
        raise ValueError("Unknown product type")
    low = _pounds(minimum)
    if low is None:
        raise ValueError("Invalid minimum")
    high = None
    if maximum is not None:
        high = _pounds(maximum)
        if high is None or high < low:
            raise ValueError("Invalid maximum")

    text = query.strip().casefold()
    matches = {}
    for code, product in catalogue.items():
        if kind is not None and product["kind"] != kind:
            continue
        name = product["name"].casefold()
        if text not in code.casefold() and text not in name:
            continue
        price = _pounds(product["price"])
        if price is None:
            raise ValueError("Invalid price")
        if price < low:
            continue
        if high is not None and price > high:
            continue
        matches[code] = product.copy()
    return matches


def watchlist():
    """Reserved for watchlist."""


def price_alerts():
    """Reserved for price alerts."""


def recommended_asset_mix():
    """Reserved for recommended asset mix."""


def product_recommendations():
    """Reserved for product recommendations."""


def risk_measures():
    """Reserved for risk measures."""


def diversification_score():
    """Reserved for diversification score."""


def portfolio_risk_sustainability():
    """Reserved for portfolio risk sustainability."""


def portfolio_text_report():
    """Reserved for portfolio text report."""
