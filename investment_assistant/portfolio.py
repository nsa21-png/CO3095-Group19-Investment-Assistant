"""Portfolio model, holdings and file storage (user stories #10 to #18).

Skeleton: every story has an empty function that later commits fill in.
"""


def create_portfolio(
    portfolios, name, account_type, base_currency, holder_age
):
    """Create a portfolio for one account (user story #10)."""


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
