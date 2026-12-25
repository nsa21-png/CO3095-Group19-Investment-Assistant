"""Investment product management and analysis."""


def catalogue_search(catalogue, query="", kind=None, minimum=0, maximum=None):
    """Search investment products by name, code, type and price."""

    if not isinstance(query, str):
        raise TypeError("Expected a text query")

    if kind not in (None, "fund", "share", "bond"):
        raise ValueError("Unknown product type")

    if type(minimum) is not int or minimum < 0:
        raise ValueError("Invalid minimum")

    if maximum is not None:
        if type(maximum) is not int or maximum < minimum:
            raise ValueError("Invalid maximum")

    text = query.strip().casefold()
    matches = {}

    for code, product in catalogue.items():
        if kind is not None and product["kind"] != kind:
            continue

        name = product["name"].casefold()

        if text not in code.casefold() and text not in name:
            continue

        price = product["price"]

        if price < minimum:
            continue

        if maximum is not None and price > maximum:
            continue

        matches[code] = product.copy()

    return matches


def watchlist():
    pass


def price_alerts():
    pass


def recommended_asset_mix():
    pass


def product_recommendations():
    pass


def risk_measures():
    pass


def diversification_score():
    pass


def portfolio_risk_sustainability():
    pass


def portfolio_text_report():
    pass