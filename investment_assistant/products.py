"""Products use pounds. Holdings use the portfolio's base currency."""

from decimal import Decimal, InvalidOperation
from fractions import Fraction
from statistics import pstdev

from investment_assistant.portfolio import SYMBOL_PATTERN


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


def watchlist(catalogue, saved, action="view", code=None):
    """Return a new ordered list of unique codes. Retain delisted entries."""
    if action not in ("view", "add", "remove", "clear"):
        raise ValueError("Invalid action")
    if not isinstance(saved, (list, tuple)):
        raise TypeError("Expected a list or tuple")
    if action in ("view", "clear"):
        if code is not None:
            raise ValueError("Unexpected code")
    elif not isinstance(code, str) or not code.strip():
        raise ValueError("Product code required")

    if action == "clear":
        return []
    result = []
    for item in saved:
        if not isinstance(item, str) or not item.strip():
            raise ValueError("Invalid saved code")
        if action == "remove" and item == code:
            continue
        if item not in result:
            result.append(item)
    if action == "add":
        if code not in catalogue:
            raise ValueError("Unknown product")
        if code not in result:
            result.append(code)
    return result


def price_alerts(catalogue, rules):
    """Return triggered (code, direction, target) rules for this snapshot."""
    hits = []
    seen = set()
    for code, direction, level in rules:
        if code not in catalogue:
            raise ValueError("Unknown product")
        if direction not in ("up", "down"):
            raise ValueError("Invalid direction")
        target = _pounds(level)
        if target is None:
            raise ValueError("Invalid target")
        price = _pounds(catalogue[code]["price"])
        if price is None:
            raise ValueError("Invalid price")
        if direction == "up":
            if price < target:
                continue
        elif price > target:
            continue
        rule = (code, direction, target)
        if rule not in seen:
            seen.add(rule)
            hits.append((code, direction, level))
    return hits


# Fictional classroom allocations in percentage points.
# In a tie, spare pennies go to the first category in the row.
ASSET_MIXES = {
    "low": {"bond": 70, "fund": 25, "share": 5},
    "medium": {"bond": 40, "fund": 40, "share": 20},
    "high": {"bond": 15, "fund": 35, "share": 50},
}


def recommended_asset_mix(risk_profile, contributions=()):
    """Split an example budget according to an already assessed risk level.

    Accept a level or a profile dictionary with a level. Optional amounts
    are positive GBP values supplied singly or as a list or tuple. An empty
    sequence requests percentages alone. Return fresh dictionaries keyed
    by catalogue kind. Pooled amounts are distributed in integer pennies.
    """
    if isinstance(risk_profile, dict):
        if risk_profile.get("consistent", True) is not True:
            raise ValueError("Review the inconsistent risk answers first.")
        risk_profile = risk_profile.get("level")
    if not isinstance(risk_profile, str):
        raise ValueError("A text risk level is required.")
    level = risk_profile.strip().casefold()
    if level not in ASSET_MIXES:
        raise ValueError("Choose low, medium or high risk.")

    if type(contributions) in (int, float, Decimal):
        contributions = [contributions]
    if not isinstance(contributions, (list, tuple)):
        raise ValueError("Use an amount or a list of amounts.")

    total = 0
    for value in contributions:
        amount = _pounds(value)
        if amount is None or amount == 0:
            raise ValueError("Use positive amounts in whole pennies.")
        numerator, denominator = amount.as_integer_ratio()
        total += numerator * 100 // denominator

    weights = ASSET_MIXES[level].copy()
    # Round down first, then give spare pennies to the largest remainders.
    scaled = {kind: total * percent for kind, percent in weights.items()}
    pence = {kind: value // 100 for kind, value in scaled.items()}
    spare = total - sum(pence.values())
    order = sorted(scaled, key=lambda k: scaled[k] % 100, reverse=True)
    for kind in order[:spare]:
        pence[kind] += 1

    return {"level": level, "percentages": weights, "pence": pence}


def product_recommendations(catalogue, asset_mix):
    """Pick one product per category, keeping the first on a tie."""
    if not isinstance(catalogue, dict):
        raise ValueError("Expected a product catalogue.")
    if not isinstance(asset_mix, dict):
        raise ValueError("Expected an asset mix.")

    budgets = asset_mix.get("pence")
    kinds = {"bond", "fund", "share"}
    if not isinstance(budgets, dict) or budgets.keys() != kinds:
        raise ValueError("Include budgets for bonds, funds and shares.")
    if not all(type(value) is int for value in budgets.values()):
        raise ValueError("Use whole pennies for each budget.")
    if min(budgets.values()) < 0:
        raise ValueError("Budgets cannot be negative.")
    if not any(budgets.values()):
        raise ValueError("Supply an amount when creating the mix.")

    picks = {
        kind: {"code": None, "units": 0, "left_pence": budget}
        for kind, budget in budgets.items()
    }

    for code, product in catalogue.items():
        if not isinstance(code, str) or not code.strip():
            raise ValueError("Invalid product code.")
        if not isinstance(product, dict):
            raise ValueError("Invalid catalogue entry.")

        kind = product.get("kind")
        if kind not in ("bond", "fund", "share"):
            continue

        price = _pounds(product.get("price"))
        if price is None:
            raise ValueError("Invalid product price.")
        if price == 0:
            continue

        numerator, denominator = price.as_integer_ratio()
        price_pence = numerator * 100 // denominator
        units, change = divmod(budgets[kind], price_pence)

        if units == 0:
            continue
        if change < picks[kind]["left_pence"]:
            picks[kind] = {"code": code, "units": units, "left_pence": change}

    return picks



def risk_measures(values):
    """Describe changes between equally spaced product or portfolio values.

    Supply consecutive GBP prices or portfolio totals with no deposits or
    withdrawals. Volatility is the population standard deviation of the
    observed percentage returns. Drawdown measures the greatest percentage
    drop from a previous peak. A final zero represents a complete loss.
    """
    if not isinstance(values, (list, tuple)):
        raise ValueError("Supply a list or tuple of values.")
    if len(values) < 2:
        raise ValueError("At least two values are needed.")
    previous = _pounds(values[0])
    if previous is None or previous == 0:
        raise ValueError("Start with a positive amount in whole pennies.")

    def percentage(rate):
        """Round in decimal before converting to a display value."""
        try:
            return float(round(rate * 100, 2))
        except InvalidOperation as error:
            raise ValueError("Percentage too large to display.") from error

    peak = previous
    max_drop = Decimal(0)
    losses = 0
    returns = []
    for value in values[1:]:
        if previous == 0:
            raise ValueError("A zero can only be the last value.")
        current = _pounds(value)
        if current is None:
            raise ValueError("Invalid price or portfolio total.")
        change = (current - previous) / previous
        returns.append(change)
        if change < 0:
            losses += 1
        if current > peak:
            peak = current
        drop = (peak - current) / peak
        if drop > max_drop:
            max_drop = drop
        previous = current

    return {
        "periods": len(returns),
        "down_periods": losses,
        "volatility_pct": percentage(pstdev(returns)),
        "max_drawdown_pct": percentage(max_drop),
        "worst_return_pct": percentage(min(returns)),
    }


def diversification_score(holdings):
    """Measure the spread of portfolio value across distinct symbols.

    Use the rows from portfolio_performance, all in one currency. The
    score is 100 times the probability that two independent draws by
    value land on different symbols. The first symbol wins a tie.
    """
    if not isinstance(holdings, (list, tuple)):
        raise ValueError("Supply holdings as a list or tuple.")
    if not holdings:
        raise ValueError("Add a holding before checking diversification.")

    totals = {}
    for row in holdings:
        if not isinstance(row, dict):
            raise ValueError("Each holding needs a symbol and a value.")
        symbol = row.get("symbol")
        if not isinstance(symbol, str):
            raise ValueError("A holding symbol must be text.")
        symbol = symbol.strip().upper()
        if not SYMBOL_PATTERN.fullmatch(symbol):
            raise ValueError("Invalid holding symbol.")
        amount = _pounds(row.get("value"))
        if amount is None:
            raise ValueError(
                "Use a non-negative amount with up to two decimals.")
        if amount == 0:
            continue
        numerator, denominator = amount.as_integer_ratio()
        units = numerator * 100 // denominator
        totals[symbol] = totals.get(symbol, 0) + units

    if not totals:
        raise ValueError("At least one holding must have a positive value.")
    total = sum(totals.values())
    largest = max(totals, key=totals.get)
    # Combine repeated symbols before squaring. Round only for display.
    same = sum(value * value for value in totals.values())
    spread = 1 - Fraction(same, total * total)
    share = Fraction(totals[largest], total)
    return {
        "score": float(round(100 * spread, 2)),
        "symbols": len(totals),
        "largest_symbol": largest,
        "largest_pct": float(round(100 * share, 2)),
        "concentrated": 2 * totals[largest] > total,
    }


def portfolio_risk_sustainability(holdings, risk_profile):
    """Compare current holding values with the classroom risk allocation.

    Holdings are (asset type, current value) pairs. Cash and bonds score 0,
    funds and ETFs 1, stocks/shares 2 and crypto 3. The profile's example
    mix defines the maximum weighted score. This is an allocation proxy,
    not a prediction of losses or a measure of individual security risk.
    """
    mix = recommended_asset_mix(risk_profile)
    if not isinstance(holdings, (list, tuple)):
        raise ValueError("Supply a list or tuple of holdings.")
    weights = {"cash": 0, "bond": 0, "fund": 1, "etf": 1,
               "stock": 2, "share": 2, "crypto": 3}
    total = Decimal(0)
    weighted = Decimal(0)
    for holding in holdings:
        if not isinstance(holding, (list, tuple)) or len(holding) != 2:
            raise ValueError("Supply asset type and current value.")
        kind, value = holding
        if not isinstance(kind, str) or kind not in weights:
            raise ValueError("Unknown asset type.")
        amount = _pounds(value)
        if amount is None:
            raise ValueError("Invalid holding value.")
        if amount == 0:
            continue
        total += amount
        weighted += amount * weights[kind]
    if total == 0:
        raise ValueError("Portfolio must have a positive value.")
    target = sum(weights[kind] * percent
                 for kind, percent in mix["percentages"].items())
    score = weighted * 100 / total
    suitable = score <= target
    if suitable:
        status = "within_profile"
    else:
        status = "above_profile"
    return {"level": mix["level"], "score": float(round(score, 2)),
            "limit": target, "suitable": suitable, "status": status}


def portfolio_text_report(portfolio, path=None):
    """Generate a portfolio report and optionally save it as text."""
    from pathlib import Path
    from investment_assistant.portfolio import (
        Portfolio, portfolio_performance,
    )

    if not isinstance(portfolio, Portfolio):
        raise ValueError("A valid portfolio is required.")

    code, report = portfolio_performance(portfolio)

    lines = [
        "PORTFOLIO REPORT",
        "=" * 40,
        f"Portfolio: {portfolio.name}",
        f"Account: {portfolio.account_type}",
        f"Currency: {portfolio.base_currency}",
        "",
    ]

    if code == "EMPTY_PORTFOLIO":
        lines.extend([
            "No holdings yet.",
            "Total value: 0.00",
        ])
    elif code != "OK":
        raise ValueError(code)
    else:
        lines.append("HOLDINGS")
        allocation = {}

        for row in report["rows"]:
            symbol = row["symbol"]
            asset = row["asset_type"]
            value = row["value"]
            lines.append(
                f"{symbol} ({asset}): {value:,.2f}"
            )
            if not row["priced"]:
                lines.append("  No price set; valued at cost.")

            allocation[asset] = allocation.get(asset, 0) + value

        lines.extend([
            "",
            f"Number of holdings: {len(report['rows'])}",
            f"Total cost: {report['cost']:,.2f}",
            f"Total value: {report['value']:,.2f}",
            f"Unrealised gain/loss: {report['gain']:,.2f}",
        ])

        if report["gain_percent"] is not None:
            gain = report["gain_percent"]
            lines.append(f"Return: {gain:.2f}%")

        lines.extend(["", "ASSET ALLOCATION"])

        for asset, value in sorted(allocation.items()):
            if report["value"] > 0:
                weight = value / report["value"] * 100
            else:
                weight = 0.0
            lines.append(f"{asset}: {weight:.2f}%")

    lines.append("=" * 40)
    result = "\n".join(lines) + "\n"

    if path is not None:
        if not isinstance(path, str):
            raise ValueError("File path must be text.")
        if not path.strip():
            raise ValueError("File path cannot be empty.")

        destination = Path(path.strip())

        if destination.suffix.lower() != ".txt":
            raise ValueError("Report file must end in .txt.")

        try:
            with destination.open("x", encoding="utf-8") as handle:
                handle.write(result)
        except FileExistsError as error:
            raise ValueError("Report file already exists.") from error
        except OSError as error:
            raise ValueError("Report could not be saved.") from error

    return result
