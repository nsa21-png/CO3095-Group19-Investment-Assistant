"""Portfolio model, holdings and file storage (user stories #10 to #18).

The account rules here are simplified project rules for the assignment.
They are not tax or investment advice.
"""

import math
import re
from dataclasses import dataclass, field

OK = "OK"

ACCOUNT_TYPES = ("GIA", "ISA", "SIPP", "JISA")
WRAPPER_ACCOUNTS = ("ISA", "SIPP", "JISA")
SUPPORTED_CURRENCIES = ("GBP", "USD", "EUR")
ASSET_TYPES = ("stock", "etf", "fund", "bond", "cash", "crypto")

MAX_PORTFOLIOS = 10
MAX_NAME_LENGTH = 30
MAX_HOLDINGS = 50
MIN_ADULT_AGE = 18
MAX_AGE = 120

SYMBOL_PATTERN = re.compile(r"[A-Z0-9.\-]{1,12}")


@dataclass
class Holding:
    """One asset owned in a portfolio.

    average_cost is per unit, in the portfolio currency.
    """

    symbol: str
    asset_type: str
    quantity: float
    average_cost: float


@dataclass
class Portfolio:
    """The holdings kept in one account."""

    name: str
    account_type: str
    base_currency: str
    holdings: dict = field(default_factory=dict)


def is_positive_number(value):
    """True for a finite int or float above zero (booleans do not count)."""
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value > 0
    )


def create_portfolio(
    portfolios, name, account_type, base_currency, holder_age
):
    """Create a portfolio for one account (user story #10).

    The new portfolio is added to portfolios.

    portfolios maps existing portfolio names to Portfolio objects.
    Returns (code, portfolio): code is "OK" or an error code, and portfolio is
    None when there is an error. Each check returns as soon as it fails.
    """
    if not isinstance(name, str):
        return "NAME_NOT_TEXT", None
    clean_name = name.strip()
    if clean_name == "":
        return "NAME_EMPTY", None
    if len(clean_name) > MAX_NAME_LENGTH:
        return "NAME_TOO_LONG", None
    if account_type not in ACCOUNT_TYPES:
        return "ACCOUNT_TYPE_INVALID", None
    if base_currency not in SUPPORTED_CURRENCIES:
        return "CURRENCY_UNSUPPORTED", None
    if (
        not isinstance(holder_age, int)
        or holder_age < 0
        or holder_age > MAX_AGE
    ):
        return "AGE_INVALID", None
    if account_type == "JISA":
        if holder_age >= MIN_ADULT_AGE:
            return "JISA_ADULT", None
    elif holder_age < MIN_ADULT_AGE:
        return "UNDER_18", None
    if len(portfolios) >= MAX_PORTFOLIOS:
        return "PORTFOLIO_LIMIT", None
    if clean_name.lower() in {existing.lower() for existing in portfolios}:
        return "DUPLICATE_NAME", None
    portfolio = Portfolio(clean_name, account_type, base_currency)
    portfolios[clean_name] = portfolio
    return OK, portfolio


def add_holding(
    portfolio,
    symbol,
    asset_type,
    quantity,
    unit_price,
    currency="GBP",
    fx_rate=None,
):
    """Add a holding to a portfolio (user story #11)."""


def save_portfolios(portfolios, path):
    """Save portfolios to a file (user story #12)."""


def load_portfolios(path):
    """Load portfolios from a file (user story #12)."""


def apply_transaction(portfolio, transaction):
    """Record a buy, sell, dividend, deposit or withdrawal (user story #13)."""


def update_prices(portfolio, prices):
    """Update prices by hand or from a CSV file (user story #14)."""


def portfolio_performance(portfolio, prices):
    """Value a portfolio and show unrealised gain or loss (user story #15)."""


def tax_year_report(portfolio, tax_year):
    """Report realised gains and dividends for a tax year (user story #16)."""


def detect_imbalance(portfolio, targets):
    """Show how the money is split and flag imbalance (user story #17)."""


def suggest_rebalancing(portfolio, targets):
    """Suggest trades to restore target weights (user story #18)."""
