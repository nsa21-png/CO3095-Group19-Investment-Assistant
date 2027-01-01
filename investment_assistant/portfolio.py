"""Portfolio model, holdings and file storage (user stories #10 to #18).

The account rules here are simplified project rules for the assignment.
They are not tax or investment advice.
"""

import csv
import datetime
import io
import json
import math
import os
import re
from dataclasses import dataclass, field

OK = "OK"

ACCOUNT_TYPES = ("GIA", "ISA", "SIPP", "JISA")
WRAPPER_ACCOUNTS = ("ISA", "SIPP", "JISA")
SUPPORTED_CURRENCIES = ("GBP", "USD", "EUR")
ASSET_TYPES = ("stock", "etf", "fund", "bond", "cash", "crypto")
TRANSACTION_TYPES = ("buy", "sell", "dividend", "deposit", "withdrawal")
CASH_SYMBOL = "CASH"
MAX_AMOUNT = 10 ** 12
MAX_PRICE_ROWS = 1000

MAX_PORTFOLIOS = 10
MAX_NAME_LENGTH = 30
MAX_HOLDINGS = 50
MIN_ADULT_AGE = 18
MAX_AGE = 120
SCHEMA_VERSION = 1
MAX_FILE_BYTES = 1_000_000

SYMBOL_PATTERN = re.compile(r"[A-Z0-9.\-]{1,12}")
PRICE_PATTERN = re.compile(r"[0-9]+(?:\.[0-9]+)?")
DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
TAX_YEAR_PATTERN = re.compile(r"([0-9]{4})(?:[/-]([0-9]{2}))?")
TAX_EVENT_TYPES = ("sell", "dividend")
MIN_YEAR = 2000
MAX_YEAR = 2100
DEFAULT_TOLERANCE = 5
MAX_TOLERANCE = 50
TARGET_TOTAL = 100
TARGET_SUM_GAP = 0.05
TARGET_PIECE_PATTERN = re.compile(
    r"\s*([A-Za-z]+)\s*[=:]\s*([0-9]+(?:\.[0-9]+)?)\s*%?\s*")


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
    prices: dict = field(default_factory=dict)
    transactions: list = field(default_factory=list)


def is_positive_number(value):
    """True for a finite int or float above zero (booleans do not count)."""
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value > 0
    )


def is_finite_number(value):
    """True for a finite int or float of any sign (booleans do not count).

    A whole number too big for a float is not finite, so it gives False.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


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
    """Add a holding to a portfolio (user story #11).

    Buying more of a symbol already held merges into one holding at the
    weighted average cost. fx_rate is the number of portfolio-currency units
    that one unit of currency is worth. It is needed when currency differs
    from the portfolio's.
    Returns (code, holding): code is "OK" or an error code, and holding is None
    when there is an error. Each check returns as soon as it fails.
    """
    if portfolio is None:
        return "NO_PORTFOLIO", None
    if not isinstance(symbol, str):
        return "SYMBOL_NOT_TEXT", None
    clean_symbol = symbol.strip().upper()
    if SYMBOL_PATTERN.fullmatch(clean_symbol) is None:
        return "SYMBOL_INVALID", None
    if asset_type not in ASSET_TYPES:
        return "ASSET_TYPE_INVALID", None
    if asset_type == "crypto" and portfolio.account_type in WRAPPER_ACCOUNTS:
        return "CRYPTO_NOT_ALLOWED", None
    if not is_positive_number(quantity):
        return "QUANTITY_INVALID", None
    if asset_type == "bond" and quantity != int(quantity):
        return "BOND_WHOLE_UNITS", None
    if not is_positive_number(unit_price):
        return "PRICE_INVALID", None
    if currency not in SUPPORTED_CURRENCIES:
        return "CURRENCY_UNSUPPORTED", None
    cost = unit_price
    if currency != portfolio.base_currency:
        if not is_positive_number(fx_rate):
            return "FX_RATE_MISSING", None
        cost = unit_price * fx_rate
    existing = portfolio.holdings.get(clean_symbol)
    if existing is None:
        if len(portfolio.holdings) >= MAX_HOLDINGS:
            return "HOLDING_LIMIT", None
        holding = Holding(clean_symbol, asset_type, quantity, cost)
        portfolio.holdings[clean_symbol] = holding
        return OK, holding
    if existing.asset_type != asset_type:
        return "ASSET_TYPE_CONFLICT", None
    total_quantity = existing.quantity + quantity
    existing.average_cost = (
        existing.quantity * existing.average_cost + quantity * cost
    ) / total_quantity
    existing.quantity = total_quantity
    return OK, existing


def portfolio_to_dict(portfolio):
    """Turn a Portfolio into plain data that JSON can store."""
    return {
        "name": portfolio.name,
        "account_type": portfolio.account_type,
        "base_currency": portfolio.base_currency,
        "holdings": [
            {
                "symbol": h.symbol,
                "asset_type": h.asset_type,
                "quantity": h.quantity,
                "average_cost": h.average_cost,
            }
            for h in portfolio.holdings.values()
        ],
    }


def holding_from_dict(raw):
    """Check one stored holding and build it. Returns (code, holding)."""
    if not isinstance(raw, dict):
        return "HOLDING_NOT_OBJECT", None
    symbol = raw.get("symbol")
    if not isinstance(symbol, str) or SYMBOL_PATTERN.fullmatch(symbol) is None:
        return "SYMBOL_INVALID", None
    if raw.get("asset_type") not in ASSET_TYPES:
        return "ASSET_TYPE_INVALID", None
    if not is_positive_number(raw.get("quantity")):
        return "QUANTITY_INVALID", None
    if not is_positive_number(raw.get("average_cost")):
        return "COST_INVALID", None
    return OK, Holding(
        symbol, raw["asset_type"], raw["quantity"], raw["average_cost"]
    )


def portfolio_from_dict(entry):
    """Check one stored portfolio and build it. Returns (code, portfolio)."""
    if not isinstance(entry, dict):
        return "ENTRY_NOT_OBJECT", None
    name = entry.get("name")
    if (
        not isinstance(name, str)
        or name.strip() == ""
        or len(name) > MAX_NAME_LENGTH
    ):
        return "NAME_INVALID", None
    if entry.get("account_type") not in ACCOUNT_TYPES:
        return "ACCOUNT_TYPE_INVALID", None
    if entry.get("base_currency") not in SUPPORTED_CURRENCIES:
        return "CURRENCY_UNSUPPORTED", None
    holdings = entry.get("holdings")
    if not isinstance(holdings, list):
        return "HOLDINGS_INVALID", None
    if len(holdings) > MAX_HOLDINGS:
        return "HOLDING_LIMIT", None
    portfolio = Portfolio(
        name.strip(), entry["account_type"], entry["base_currency"]
    )
    for raw in holdings:
        code, holding = holding_from_dict(raw)
        if code != OK:
            return code, None
        if holding.symbol in portfolio.holdings:
            return "DUPLICATE_SYMBOL", None
        portfolio.holdings[holding.symbol] = holding
    return OK, portfolio


def parse_portfolio_json(text):
    """Turn the text of a saved file into portfolios.

    Returns (code, portfolios).

    On any error the code names the problem (with the entry number after a
    colon when one entry is at fault) and portfolios is an empty dict.
    """
    if text.strip() == "":
        return "EMPTY_FILE", {}
    try:
        data = json.loads(text)
    except (ValueError, RecursionError):
        return "CORRUPT_JSON", {}
    if not isinstance(data, dict):
        return "BAD_FORMAT", {}
    version = data.get("version")
    if not isinstance(version, int) or isinstance(version, bool):
        return "VERSION_MISSING", {}
    if version > SCHEMA_VERSION:
        return "NEWER_VERSION", {}
    if version < 1:
        return "BAD_VERSION", {}
    entries = data.get("portfolios")
    if not isinstance(entries, list):
        return "BAD_FORMAT", {}
    if len(entries) > MAX_PORTFOLIOS:
        return "TOO_MANY_PORTFOLIOS", {}
    portfolios = {}
    names = set()
    for index, entry in enumerate(entries):
        code, portfolio = portfolio_from_dict(entry)
        if code != OK:
            return code + ":" + str(index), {}
        if portfolio.name.lower() in names:
            return "DUPLICATE_NAME:" + str(index), {}
        names.add(portfolio.name.lower())
        portfolios[portfolio.name] = portfolio
    return OK, portfolios


def save_portfolios(portfolios, path):
    """Write all portfolios to a JSON file at path (user story #12).

    Returns a code.
    """
    if not isinstance(path, str) or path.strip() == "":
        return "PATH_INVALID"
    if not isinstance(portfolios, dict):
        return "PORTFOLIOS_INVALID"
    if len(portfolios) > MAX_PORTFOLIOS:
        return "TOO_MANY_PORTFOLIOS"
    for name, portfolio in portfolios.items():
        if not isinstance(portfolio, Portfolio):
            return "PORTFOLIO_INVALID"
        if name != portfolio.name:
            return "NAME_MISMATCH"
    if os.path.isdir(path):
        return "PATH_IS_DIRECTORY"
    folder = os.path.dirname(path)
    if folder != "" and not os.path.isdir(folder):
        return "FOLDER_MISSING"
    if os.path.exists(path) and not os.access(path, os.W_OK):
        return "READ_ONLY"
    data = {
        "version": SCHEMA_VERSION,
        "portfolios": [portfolio_to_dict(p) for p in portfolios.values()],
    }
    temp_path = path + ".tmp"
    try:
        with open(temp_path, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
        os.replace(temp_path, path)
    except (OSError, ValueError):
        return "WRITE_FAILED"
    return OK


def load_portfolios(path):
    """Read portfolios back from a JSON file (user story #12).

    Returns (code, portfolios).

    A file that does not exist yet is not an error for a first run: the code is
    "NO_FILE" and portfolios is an empty dict.
    """
    if not isinstance(path, str) or path.strip() == "":
        return "PATH_INVALID", {}
    if not path.lower().endswith(".json"):
        return "NOT_JSON_FILE", {}
    if not os.path.exists(path):
        return "NO_FILE", {}
    if os.path.isdir(path):
        return "PATH_IS_DIRECTORY", {}
    size = os.path.getsize(path)
    if size == 0:
        return "EMPTY_FILE", {}
    if size > MAX_FILE_BYTES:
        return "FILE_TOO_LARGE", {}
    try:
        with open(path, "r", encoding="utf-8-sig") as handle:
            text = handle.read()
    except UnicodeDecodeError:
        return "NOT_TEXT", {}
    except OSError:
        return "READ_FAILED", {}
    return parse_portfolio_json(text)


def find_holding(portfolio, symbol):
    """Look up a symbol that the portfolio holds (user story #13).

    The symbol is trimmed and put in capitals first, as add_holding does.
    Returns (code, holding): code is "OK" or an error code, and holding is
    None when there is an error.
    """
    if portfolio is None:
        return "NO_PORTFOLIO", None
    if not isinstance(symbol, str):
        return "SYMBOL_NOT_TEXT", None
    holding = portfolio.holdings.get(symbol.strip().upper())
    if holding is None:
        return "NOT_HELD", None
    return OK, holding


def change_cash(portfolio, amount):
    """Add cash to a portfolio or take cash out of it (user story #13).

    Cash is kept as a holding with the symbol CASH, a quantity equal to the
    amount held and an average cost of 1. A positive amount is paid in and a
    negative amount is taken out. Amounts are rounded to 8 decimal places.
    Taking out all of the cash removes the CASH holding, and the holding
    that is returned then has a quantity of 0.
    Returns (code, holding): code is "OK" or an error code, and holding is
    None when there is an error.
    """
    if portfolio is None:
        return "NO_PORTFOLIO", None
    if not is_finite_number(amount):
        return "AMOUNT_INVALID", None
    amount = round(amount, 8)
    if amount == 0 or abs(amount) > MAX_AMOUNT:
        return "AMOUNT_INVALID", None
    cash = portfolio.holdings.get(CASH_SYMBOL)
    if cash is not None and cash.asset_type != "cash":
        return "ASSET_TYPE_CONFLICT", None
    if cash is None:
        if amount < 0:
            return "INSUFFICIENT_CASH", None
        if len(portfolio.holdings) >= MAX_HOLDINGS:
            return "HOLDING_LIMIT", None
        cash = Holding(CASH_SYMBOL, "cash", 0, 1.0)
        portfolio.holdings[CASH_SYMBOL] = cash
    new_total = round(cash.quantity + amount, 8)
    if new_total < 0:
        return "INSUFFICIENT_CASH", None
    cash.quantity = new_total
    if new_total == 0:
        del portfolio.holdings[CASH_SYMBOL]
    return OK, cash


def sell_holding(portfolio, symbol, quantity):
    """Sell some or all of a holding (user story #13).

    Quantities are rounded to 8 decimal places. The average cost per unit
    does not change when part of a holding is sold. Selling all of it
    removes the holding, and the holding that is returned then has a
    quantity of 0. Cash is not sold: use a withdrawal.
    Returns (code, holding): code is "OK" or an error code, and holding is
    None when there is an error.
    """
    code, holding = find_holding(portfolio, symbol)
    if code != OK:
        return code, None
    if not is_finite_number(quantity) or round(quantity, 8) <= 0:
        return "QUANTITY_INVALID", None
    if holding.asset_type == "cash":
        return "USE_WITHDRAWAL", None
    if holding.asset_type == "bond" and quantity != int(quantity):
        return "BOND_WHOLE_UNITS", None
    remaining = round(holding.quantity - quantity, 8)
    if remaining < 0:
        return "INSUFFICIENT_QUANTITY", None
    if remaining == 0:
        holding.quantity = 0
        del portfolio.holdings[holding.symbol]
    else:
        holding.quantity = remaining
    return OK, holding


def apply_transaction(portfolio, transaction):
    """Record a buy, sell, dividend, deposit or withdrawal (user story #13).

    transaction is a dict with a "type" (letter case and spaces around it do
    not matter) and the fields that the type needs:
      buy         symbol, asset_type, quantity, price, and optionally
                  currency and fx_rate (the same rules as add_holding)
      sell        symbol, quantity
      dividend    symbol, amount (cash received, in the portfolio currency)
      deposit     amount
      withdrawal  amount
    Dividends, deposits and withdrawals change the CASH holding. Buying and
    selling change only the asset itself, not the cash.
    Returns (code, holding): code is "OK" or an error code, and holding is
    the holding that changed, or None when there is an error. Each check
    returns as soon as it fails.
    """
    if portfolio is None:
        return "NO_PORTFOLIO", None
    if not isinstance(transaction, dict):
        return "TRANSACTION_INVALID", None
    kind = transaction.get("type")
    if not isinstance(kind, str):
        return "TYPE_INVALID", None
    kind = kind.strip().lower()
    if kind not in TRANSACTION_TYPES:
        return "TYPE_INVALID", None
    if kind == "buy":
        if transaction.get("asset_type") == "cash":
            return "USE_DEPOSIT", None
        return add_holding(
            portfolio,
            transaction.get("symbol"),
            transaction.get("asset_type"),
            transaction.get("quantity"),
            transaction.get("price"),
            transaction.get("currency", portfolio.base_currency),
            transaction.get("fx_rate"),
        )
    if kind == "sell":
        return sell_holding(
            portfolio, transaction.get("symbol"), transaction.get("quantity"))
    if kind == "dividend":
        code, holding = find_holding(portfolio, transaction.get("symbol"))
        if code != OK:
            return code, None
        if holding.asset_type == "cash":
            return "DIVIDEND_ON_CASH", None
    amount = transaction.get("amount")
    if not is_finite_number(amount) or amount <= 0:
        return "AMOUNT_INVALID", None
    if kind == "withdrawal":
        amount = -amount
    return change_cash(portfolio, amount)


def update_prices(portfolio, prices, skip_unknown=False):
    """Set the latest price of some holdings (user story #14).

    prices maps symbols to prices per unit in the portfolio currency. The
    symbols are trimmed and put in capitals. The new prices are kept in
    portfolio.prices. They are not saved with the portfolio, because they
    go out of date. All of the prices are checked first, so one bad price
    changes nothing. With skip_unknown, a symbol that the portfolio does not
    hold is skipped instead of being an error (a CSV file often lists more
    symbols than one portfolio holds).
    Returns (code, count): code is "OK" or an error code, and count is the
    number of prices set.
    """
    if portfolio is None:
        return "NO_PORTFOLIO", 0
    if not isinstance(prices, dict) or not prices:
        return "PRICES_INVALID", 0
    clean = {}
    for raw_symbol, price in prices.items():
        code, holding = find_holding(portfolio, raw_symbol)
        if code == "NOT_HELD" and skip_unknown:
            continue
        if code != OK:
            return code, 0
        if holding.asset_type == "cash":
            return "CASH_PRICE_FIXED", 0
        if not is_finite_number(price) or price <= 0:
            return "PRICE_INVALID", 0
        if holding.symbol in clean:
            return "DUPLICATE_SYMBOL", 0
        clean[holding.symbol] = price
    portfolio.prices.update(clean)
    return OK, len(clean)


def parse_prices_csv(text):
    """Read prices from the text of a CSV file (user story #14).

    The first row must be the header "symbol,price". Blank rows are
    skipped. Symbols are put in capitals. A price is plain digits with an
    optional decimal part, above 0.
    Returns (code, prices): code is "OK" or an error code, and prices maps
    each symbol to its price. A code for a row ends in a colon and the line
    number in the file, such as PRICE_INVALID:3.
    """
    if not isinstance(text, str):
        return "CSV_NOT_TEXT", {}
    reader = csv.reader(io.StringIO(text.lstrip("\ufeff")))
    prices = {}
    header_seen = False
    try:
        for row in reader:
            line = reader.line_num
            if not any(cell.strip() for cell in row):
                continue
            if not header_seen:
                if [cell.strip().lower() for cell in row] != [
                        "symbol", "price"]:
                    return "CSV_HEADER_INVALID", {}
                header_seen = True
                continue
            if len(row) != 2:
                return "CSV_ROW_INVALID:" + str(line), {}
            symbol = row[0].strip().upper()
            if SYMBOL_PATTERN.fullmatch(symbol) is None:
                return "SYMBOL_INVALID:" + str(line), {}
            if symbol in prices:
                return "DUPLICATE_SYMBOL:" + str(line), {}
            text_price = row[1].strip()
            if PRICE_PATTERN.fullmatch(text_price) is None:
                return "PRICE_INVALID:" + str(line), {}
            price = float(text_price)
            if not is_positive_number(price):
                return "PRICE_INVALID:" + str(line), {}
            if len(prices) >= MAX_PRICE_ROWS:
                return "TOO_MANY_ROWS", {}
            prices[symbol] = price
    except csv.Error:
        return "CSV_INVALID", {}
    if not header_seen:
        return "CSV_EMPTY", {}
    if not prices:
        return "CSV_NO_PRICES", {}
    return OK, prices


def load_prices_csv(portfolio, path):
    """Set prices from a local CSV file (user story #14).

    The file needs the header "symbol,price". Symbols that the portfolio
    does not hold are skipped. Nothing is set if the file has an error.
    Returns (code, count): code is "OK" or an error code, and count is the
    number of prices set.
    """
    if portfolio is None:
        return "NO_PORTFOLIO", 0
    if not isinstance(path, str) or path.strip() == "":
        return "PATH_INVALID", 0
    if not path.lower().endswith(".csv"):
        return "NOT_CSV_FILE", 0
    if not os.path.exists(path):
        return "NO_FILE", 0
    if os.path.isdir(path):
        return "PATH_IS_DIRECTORY", 0
    size = os.path.getsize(path)
    if size == 0:
        return "EMPTY_FILE", 0
    if size > MAX_FILE_BYTES:
        return "FILE_TOO_LARGE", 0
    try:
        with open(path, "r", encoding="utf-8-sig", newline="") as handle:
            text = handle.read()
    except UnicodeDecodeError:
        return "NOT_TEXT", 0
    except OSError:
        return "READ_FAILED", 0
    code, prices = parse_prices_csv(text)
    if code != OK:
        return code, 0
    return update_prices(portfolio, prices, True)


def value_holding(holding, price):
    """Value one holding at a price per unit (user story #15).

    price is the latest price per unit, or None when none is known. Cash
    is always worth 1 per unit. A holding with no usable price is valued
    at what it cost, so it shows no gain or loss, and its row says it is
    not priced. Money is rounded to 2 decimal places.
    Returns a dict: symbol, asset_type, quantity, price, priced, cost,
    value, gain and gain_percent (None when the cost is 0).
    """
    cost = holding.quantity * holding.average_cost
    priced = True
    if holding.asset_type == "cash":
        price = 1.0
    elif (not is_finite_number(price) or price <= 0
            or not math.isfinite(holding.quantity * price)):
        price = holding.average_cost
        priced = False
    value = holding.quantity * price
    gain = value - cost
    return {
        "symbol": holding.symbol,
        "asset_type": holding.asset_type,
        "quantity": holding.quantity,
        "price": price,
        "priced": priced,
        "cost": round(cost, 2),
        "value": round(value, 2),
        "gain": round(gain, 2),
        "gain_percent": round(gain / cost * 100, 2) if cost > 0 else None,
    }


def portfolio_performance(portfolio):
    """Value a portfolio and show unrealised gain or loss (user story #15).

    Each holding is valued at its latest price (portfolio.prices), and the
    gain is the value minus what it cost. Returns (code, report): code is
    "OK", NO_PORTFOLIO or EMPTY_PORTFOLIO, and report is None unless the
    code is "OK". The report is a dict:
      currency, cost, value, gain, gain_percent (None when the cost is 0),
      rows (the rows of value_holding, largest value first, each with a
      weight: its percentage of the total value), best and worst (the
      symbols with the highest and lowest gain_percent among the priced
      holdings that are not cash, or None), and unpriced (symbols valued
      at cost, in alphabetical order).
    """
    if portfolio is None:
        return "NO_PORTFOLIO", None
    if not portfolio.holdings:
        return "EMPTY_PORTFOLIO", None
    rows = [
        value_holding(holding, portfolio.prices.get(holding.symbol))
        for holding in portfolio.holdings.values()]
    rows.sort(key=lambda row: (-row["value"], row["symbol"]))
    cost = round(sum(row["cost"] for row in rows), 2)
    value = round(sum(row["value"] for row in rows), 2)
    best = worst = None
    unpriced = []
    for row in rows:
        row["weight"] = (
            round(row["value"] / value * 100, 2) if value > 0 else 0.0)
        if not row["priced"]:
            unpriced.append(row["symbol"])
        elif row["asset_type"] != "cash" and row["gain_percent"] is not None:
            if best is None or row["gain_percent"] > best["gain_percent"]:
                best = row
            if worst is None or row["gain_percent"] < worst["gain_percent"]:
                worst = row
    gain = round(value - cost, 2)
    return OK, {
        "currency": portfolio.base_currency,
        "cost": cost,
        "value": value,
        "gain": gain,
        "gain_percent": round(gain / cost * 100, 2) if cost > 0 else None,
        "rows": rows,
        "best": best["symbol"] if best else None,
        "worst": worst["symbol"] if worst else None,
        "unpriced": sorted(unpriced),
    }


def parse_date(text):
    """Check a date written as YYYY-MM-DD (user story #16).

    Spaces around the date are ignored. The date must be a real date in the
    years 2000 to 2100.
    Returns (code, date): code is "OK" or "DATE_INVALID", and date is the
    trimmed text, or None when there is an error.
    """
    if not isinstance(text, str):
        return "DATE_INVALID", None
    text = text.strip()
    if not DATE_PATTERN.fullmatch(text):
        return "DATE_INVALID", None
    year, month, day = int(text[:4]), int(text[5:7]), int(text[8:])
    if year < MIN_YEAR or year > MAX_YEAR:
        return "DATE_INVALID", None
    try:
        datetime.date(year, month, day)
    except ValueError:
        return "DATE_INVALID", None
    return OK, text


def parse_tax_year(value):
    """Work out the dates of a UK tax year (user story #16).

    A tax year runs from 6 April to 5 April. It is given as the year that it
    starts in, as a whole number (2026) or as text: "2026", "2026/27" or
    "2026-27". When the second year is written it must be the next one. The
    starting year must be from 2000 to 2100.
    Returns (code, span): code is "OK" or "TAX_YEAR_INVALID". The span is
    (label, start, end), such as ("2026/27", "2026-04-06", "2027-04-05"),
    or None when there is an error.
    """
    if isinstance(value, bool):
        return "TAX_YEAR_INVALID", None
    if isinstance(value, str):
        match = TAX_YEAR_PATTERN.fullmatch(value.strip())
        if match is None:
            return "TAX_YEAR_INVALID", None
        year = int(match.group(1))
        if (match.group(2) is not None
                and int(match.group(2)) != (year + 1) % 100):
            return "TAX_YEAR_INVALID", None
    elif isinstance(value, int):
        year = value
    else:
        return "TAX_YEAR_INVALID", None
    if year < MIN_YEAR or year > MAX_YEAR:
        return "TAX_YEAR_INVALID", None
    label = f"{year}/{(year + 1) % 100:02d}"
    return OK, (label, f"{year}-04-06", f"{year + 1}-04-05")


def record_dated_transaction(portfolio, transaction):
    """Record a sale or a dividend with its date (user story #16).

    The tax-year report needs to know when a sale or a dividend happened, so
    these two are recorded here. transaction is a dict like the one that
    apply_transaction takes, with these fields as well:
      type   "sell" or "dividend" only (other types have no date to keep)
      date   YYYY-MM-DD, a real date in the years 2000 to 2100
      price  for a sale: the price per unit that it sold for, in the
             portfolio currency, above 0
    The sale or dividend is applied to the portfolio by apply_transaction.
    Only when that works is a record added to portfolio.transactions. The
    record of a sale keeps the quantity, the price and the average cost per
    unit at the time. The record of a dividend keeps the amount. When there
    is an error nothing changes. The records are not saved in the file.
    Returns (code, holding): code is "OK" or an error code, and holding is
    the holding that changed, or None when there is an error.
    """
    if portfolio is None:
        return "NO_PORTFOLIO", None
    if not isinstance(transaction, dict):
        return "TRANSACTION_INVALID", None
    kind = transaction.get("type")
    if isinstance(kind, str):
        kind = kind.strip().lower()
    if kind not in TAX_EVENT_TYPES:
        return "TYPE_NOT_DATED", None
    code, date = parse_date(transaction.get("date"))
    if code != OK:
        return code, None
    price = transaction.get("price")
    if kind == "sell" and (not is_finite_number(price) or price <= 0):
        return "PRICE_INVALID", None
    code, asset = find_holding(portfolio, transaction.get("symbol"))
    if code != OK:
        return code, None
    code, holding = apply_transaction(portfolio, transaction)
    if code != OK:
        return code, None
    record = {"date": date, "type": kind, "symbol": asset.symbol}
    if kind == "sell":
        record["quantity"] = round(transaction["quantity"], 8)
        record["price"] = price
        record["cost"] = asset.average_cost
    else:
        record["amount"] = round(transaction["amount"], 8)
    portfolio.transactions.append(record)
    return OK, holding


def tax_year_report(portfolio, tax_year):
    """Report realised gains and dividends for a tax year (user story #16).

    Uses the sales and dividends that record_dated_transaction kept, whose
    date falls from 6 April to 5 April of the tax year (see
    parse_tax_year for how the year is given). For each sale the gain is
    the proceeds minus the cost, which is the quantity sold times the
    average cost per unit at the time. Money is rounded to 2 decimal places.
    The totals add up the rounded rows. Sales are listed by date and then
    symbol, and so are dividends.
    Returns (code, report). The code is "NO_PORTFOLIO", "TAX_YEAR_INVALID"
    or "NO_ACTIVITY" (no sale and no dividend in that year), with None as the
    report, or "OK". The report has the tax_year label, start and end dates,
    currency, account_type, taxable (False for ISA, SIPP and JISA accounts),
    sales, dividends, gains, losses (as a positive number), net_gain and
    dividend_total.
    """
    if portfolio is None:
        return "NO_PORTFOLIO", None
    code, span = parse_tax_year(tax_year)
    if code != OK:
        return code, None
    label, start, end = span
    sales, dividends = [], []
    gains = losses = 0.0
    for event in portfolio.transactions:
        if event["date"] < start or event["date"] > end:
            continue
        if event["type"] == "sell":
            proceeds = round(event["price"] * event["quantity"], 2)
            cost = round(event["cost"] * event["quantity"], 2)
            gain = round(proceeds - cost, 2)
            sales.append({
                "date": event["date"], "symbol": event["symbol"],
                "quantity": event["quantity"], "price": event["price"],
                "proceeds": proceeds, "cost": cost, "gain": gain})
            if gain > 0:
                gains += gain
            elif gain < 0:
                losses -= gain
        elif event["type"] == "dividend":
            dividends.append({
                "date": event["date"], "symbol": event["symbol"],
                "amount": round(event["amount"], 2)})
    if not sales and not dividends:
        return "NO_ACTIVITY", None
    sales.sort(key=lambda row: (row["date"], row["symbol"]))
    dividends.sort(key=lambda row: (row["date"], row["symbol"]))
    return OK, {
        "tax_year": label, "start": start, "end": end,
        "currency": portfolio.base_currency,
        "account_type": portfolio.account_type,
        "taxable": portfolio.account_type not in WRAPPER_ACCOUNTS,
        "sales": sales, "dividends": dividends,
        "gains": round(gains, 2), "losses": round(losses, 2),
        "net_gain": round(gains - losses, 2),
        "dividend_total": round(sum(row["amount"] for row in dividends), 2),
    }


def parse_targets_text(text):
    """Read target weights typed as text (user story #17).

    The text looks like "stock=60, bond=30, cash=10". Each piece is an
    asset type, then = or :, then a number with an optional % sign. Types
    are not case sensitive. Returns (code, targets): code is "OK",
    TARGETS_TEXT_INVALID (not text, blank, or a piece that does not fit)
    or TARGETS_DUPLICATE (a type written twice), and targets is a dict of
    lowercase type to float, or None unless the code is "OK". The types
    and the numbers are checked by check_targets, not here.
    """
    if not isinstance(text, str) or not text.strip():
        return "TARGETS_TEXT_INVALID", None
    targets = {}
    for piece in text.split(","):
        match = TARGET_PIECE_PATTERN.fullmatch(piece)
        if match is None:
            return "TARGETS_TEXT_INVALID", None
        name = match.group(1).lower()
        if name in targets:
            return "TARGETS_DUPLICATE", None
        targets[name] = float(match.group(2))
    return OK, targets


def check_targets(targets):
    """Check target weights for the asset types (user story #17).

    targets is a dict of asset type to the percentage of the portfolio
    value that it should have, from 0 to 100. Types are not case
    sensitive. Returns (code, clean): code is "OK", TARGETS_INVALID (not a
    dict, or empty), TARGET_TYPE_INVALID (a key that is not text or not
    one of ASSET_TYPES), TARGETS_DUPLICATE (two keys that differ only in
    case), TARGET_VALUE_INVALID (a value that is not a finite number from
    0 to 100, booleans included) or TARGETS_SUM_INVALID (the values do
    not add up to 100, give or take 0.05). clean is a dict of lowercase
    type to float, or None unless the code is "OK".
    """
    if not isinstance(targets, dict) or not targets:
        return "TARGETS_INVALID", None
    clean = {}
    for name, value in targets.items():
        key = name.strip().lower() if isinstance(name, str) else None
        if key not in ASSET_TYPES:
            return "TARGET_TYPE_INVALID", None
        if key in clean:
            return "TARGETS_DUPLICATE", None
        if not is_finite_number(value) or value < 0 or value > 100:
            return "TARGET_VALUE_INVALID", None
        clean[key] = float(value)
    if round(abs(sum(clean.values()) - TARGET_TOTAL), 2) > TARGET_SUM_GAP:
        return "TARGETS_SUM_INVALID", None
    return OK, clean


def detect_imbalance(portfolio, targets, tolerance=DEFAULT_TOLERANCE):
    """Show how the money is split and flag imbalance (user story #17).

    The value of each holding comes from portfolio_performance, so prices
    work as they do there. The value is added up for each asset type and
    compared with its target weight (see check_targets). A type is "over"
    when its weight is more than tolerance percentage points above its
    target, "under" when it is more than that below, and "ok" otherwise
    (a gap equal to tolerance is ok). A type that is held but has no
    target has a target of 0. tolerance is a number from 0 to 50 and
    defaults to 5.
    Returns (code, report). The code is "OK", NO_PORTFOLIO, one of the
    codes of check_targets, TOLERANCE_INVALID, EMPTY_PORTFOLIO, or
    ZERO_VALUE (the holdings are worth nothing). The report is None unless
    the code is "OK". The report is a dict:
      currency, value (the total), tolerance, rows (one for each type that
      is held or has a target, the biggest gap first, each with
      asset_type, value, weight, target, difference (weight minus
      target), status and targeted), imbalanced (True when any type is
      not ok), off_target (the types that are not ok, in alphabetical
      order), largest_gap_type, largest_gap (its difference without the
      sign) and unpriced (symbols valued at cost).
    """
    if portfolio is None:
        return "NO_PORTFOLIO", None
    code, wanted = check_targets(targets)
    if code != OK:
        return code, None
    if (not is_finite_number(tolerance) or tolerance < 0
            or tolerance > MAX_TOLERANCE):
        return "TOLERANCE_INVALID", None
    code, report = portfolio_performance(portfolio)
    if code != OK:
        return code, None
    if report["value"] <= 0:
        return "ZERO_VALUE", None
    held = {}
    for row in report["rows"]:
        held[row["asset_type"]] = (
            held.get(row["asset_type"], 0) + row["value"])
    rows = []
    off_target = []
    for asset_type in sorted(set(held) | set(wanted)):
        weight = round(held.get(asset_type, 0) / report["value"] * 100, 2)
        target = wanted.get(asset_type, 0.0)
        difference = round(weight - target, 2) + 0.0
        if difference > tolerance:
            status = "over"
        elif difference < -tolerance:
            status = "under"
        else:
            status = "ok"
        if status != "ok":
            off_target.append(asset_type)
        rows.append({
            "asset_type": asset_type,
            "value": round(held.get(asset_type, 0), 2),
            "weight": weight,
            "target": target,
            "difference": difference,
            "status": status,
            "targeted": asset_type in wanted,
        })
    rows.sort(key=lambda row: (-abs(row["difference"]), row["asset_type"]))
    return OK, {
        "currency": report["currency"],
        "value": report["value"],
        "tolerance": float(tolerance),
        "rows": rows,
        "imbalanced": bool(off_target),
        "off_target": off_target,
        "largest_gap_type": rows[0]["asset_type"],
        "largest_gap": abs(rows[0]["difference"]),
        "unpriced": report["unpriced"],
    }


def suggest_rebalancing(portfolio, targets, tolerance=0, min_trade=0):
    """Suggest trades to restore target weights (user story #18).

    The split is found as in detect_imbalance, so prices, targets and
    tolerance work as they do there. Here tolerance defaults to 0, so
    every type that is not on its target gets a trade. A type that is
    within tolerance percentage points of its target is left alone.
    For each other type the trade is the money that moves it to its
    target value: a "sell" when the type is over, a "buy" when it is
    under. A trade smaller than min_trade (a number from 0 to MAX_AMOUNT,
    in the portfolio currency) is left out, and so is a trade that rounds
    to nothing.
    Returns (code, report). The code is "OK", MIN_TRADE_INVALID, or any
    code of detect_imbalance. The report is None unless the code is "OK".
    The report is a dict:
      currency, value (the total), tolerance, min_trade, trades (sells
      first, then buys, the biggest amount first, each with asset_type,
      action, amount, current_value, target_value, weight and target),
      balanced (True when there is no trade), sell_total, buy_total,
      net_cash (buy_total minus sell_total; it is near 0 when every
      off-target type is traded) and unpriced (symbols valued at cost).
    Nothing in the portfolio changes: the trades are only suggestions.
    """
    code, report = detect_imbalance(portfolio, targets, tolerance)
    if code != OK:
        return code, None
    if (not is_finite_number(min_trade) or min_trade < 0
            or min_trade > MAX_AMOUNT):
        return "MIN_TRADE_INVALID", None
    trades = []
    for row in report["rows"]:
        if row["status"] == "ok":
            continue
        target_value = report["value"] * row["target"] / 100
        amount = round(target_value - row["value"], 2)
        if amount == 0 or abs(amount) < min_trade:
            continue
        trades.append({
            "asset_type": row["asset_type"],
            "action": "buy" if amount > 0 else "sell",
            "amount": abs(amount),
            "current_value": float(row["value"]),
            "target_value": round(target_value, 2),
            "weight": row["weight"],
            "target": row["target"],
        })
    trades.sort(key=lambda trade: (
        trade["action"] != "sell", -trade["amount"], trade["asset_type"]))
    sells = [t["amount"] for t in trades if t["action"] == "sell"]
    buys = [t["amount"] for t in trades if t["action"] == "buy"]
    sell_total = round(sum(sells, 0.0), 2)
    buy_total = round(sum(buys, 0.0), 2)
    return OK, {
        "currency": report["currency"],
        "value": report["value"],
        "tolerance": report["tolerance"],
        "min_trade": float(min_trade),
        "trades": trades,
        "balanced": not trades,
        "sell_total": sell_total,
        "buy_total": buy_total,
        "net_cash": round(buy_total - sell_total, 2),
        "unpriced": report["unpriced"],
    }
