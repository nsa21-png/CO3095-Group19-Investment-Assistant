"""White-box tests: mutation testing (user story #16).

Tool: unittest. Each mutant is a copy of parse_date, parse_tax_year,
record_dated_transaction or tax_year_report with one small fault, made with
these operators: ROR relational operator replacement, COR conditional
operator replacement, AOR arithmetic operator replacement, UOI unary
operator insertion or removal, SVR scalar variable replacement, CRP
constant replacement and MCD method call deletion (taking a call such as
strip() or sort() out of the code). A mutant is killed when at least one
test input gives a different result from the original function. For the
two functions that change a portfolio, "result" includes the records and the
holdings that the call leaves behind.

Mutation score = killed / (total - equivalent). The score is checked by
test_every_mutant_is_killed, and the equivalent mutants (which no input
can tell apart from the original) are listed in EQUIVALENT with the reason.
"""

import inspect
import math
import unittest

from investment_assistant import portfolio as portfolio_module
from investment_assistant.portfolio import Holding, Portfolio

D = "parse_date"
Y = "parse_tax_year"
R = "record_dated_transaction"
T = "tax_year_report"

# Number, function, operator, original code, mutated code.
MUTANTS = [
    (1, D, "UOI", 'if not isinstance(text, str):',
     'if isinstance(text, str):'),
    (2, D, "SVR", 'return "DATE_INVALID", None\n    text = text.strip()',
     'return "DATE_INVALID", text\n    text = text.strip()'),
    (3, D, "MCD", 'text = text.strip()', 'text = text'),
    (4, D, "UOI", 'if not DATE_PATTERN.fullmatch(text):',
     'if DATE_PATTERN.fullmatch(text):'),
    (5, D, "SVR", 'DATE_PATTERN.fullmatch(text)', 'DATE_PATTERN.match(text)'),
    (6, D, "CRP", 'int(text[:4])', 'int(text[:3])'),
    (7, D, "CRP", 'int(text[5:7])', 'int(text[5:6])'),
    (8, D, "CRP", 'int(text[8:])', 'int(text[9:])'),
    (9, D, "ROR", 'year < MIN_YEAR', 'year <= MIN_YEAR'),
    (10, D, "ROR", 'year < MIN_YEAR', 'year > MIN_YEAR'),
    (11, D, "ROR", 'year > MAX_YEAR', 'year >= MAX_YEAR'),
    (12, D, "ROR", 'year > MAX_YEAR', 'year < MAX_YEAR'),
    (13, D, "COR", 'year < MIN_YEAR or year > MAX_YEAR',
     'year < MIN_YEAR and year > MAX_YEAR'),
    (14, D, "SVR", 'datetime.date(year, month, day)',
     'datetime.date(year, day, month)'),
    (15, D, "SVR", 'return OK, text', 'return OK, None'),
    (16, Y, "UOI", 'if isinstance(value, bool):',
     'if not isinstance(value, bool):'),
    (17, Y, "SVR", 'if isinstance(value, bool):',
     'if isinstance(value, str):'),
    (18, Y, "MCD", 'fullmatch(value.strip())', 'fullmatch(value)'),
    (19, Y, "SVR", 'TAX_YEAR_PATTERN.fullmatch(', 'TAX_YEAR_PATTERN.match('),
    (20, Y, "UOI", 'if match is None:', 'if match is not None:'),
    (21, Y, "SVR", 'year = int(match.group(1))', 'year = int(match.group(2))'),
    (22, Y, "ROR", '(match.group(2) is not None', '(match.group(2) is None'),
    (23, Y, "COR", 'is not None\n                and int(',
     'is not None\n                or int('),
    (24, Y, "ROR", 'int(match.group(2)) != (year + 1) % 100',
     'int(match.group(2)) == (year + 1) % 100'),
    (25, Y, "AOR", 'int(match.group(2)) != (year + 1) % 100',
     'int(match.group(2)) != (year - 1) % 100'),
    (26, Y, "AOR", '!= (year + 1) % 100', '!= (year + 1) % 10'),
    (27, Y, "SVR", 'elif isinstance(value, int):',
     'elif isinstance(value, float):'),
    (28, Y, "SVR", 'year = value', 'year = 0'),
    (29, Y, "ROR", 'year < MIN_YEAR', 'year <= MIN_YEAR'),
    (30, Y, "ROR", 'year < MIN_YEAR', 'year > MIN_YEAR'),
    (31, Y, "ROR", 'year > MAX_YEAR', 'year >= MAX_YEAR'),
    (32, Y, "COR", 'year < MIN_YEAR or year > MAX_YEAR',
     'year < MIN_YEAR and year > MAX_YEAR'),
    (33, Y, "AOR", 'f"{year}/{(year + 1) % 100:02d}"',
     'f"{year}/{(year - 1) % 100:02d}"'),
    (34, Y, "CRP", '% 100:02d}', '% 100:d}'),
    (35, Y, "AOR", 'f"{year + 1}-04-05"', 'f"{year - 1}-04-05"'),
    (36, Y, "CRP", 'f"{year}-04-06"', 'f"{year}-04-05"'),
    (37, Y, "CRP", 'f"{year + 1}-04-05"', 'f"{year + 1}-04-06"'),
    (38, Y, "SVR", 'return OK, (label, f"{year}-04-06", f"{year + 1}-04-05")',
     'return OK, None'),
    (39, R, "ROR", 'if portfolio is None:', 'if portfolio is not None:'),
    (40, R, "SVR", 'return "NO_PORTFOLIO", None',
     'return "NO_PORTFOLIO", portfolio'),
    (41, R, "UOI", 'if not isinstance(transaction, dict):',
     'if isinstance(transaction, dict):'),
    (42, R, "SVR", 'return "TRANSACTION_INVALID", None',
     'return "TYPE_NOT_DATED", None'),
    (43, R, "CRP", 'transaction.get("type")', 'transaction.get("kind")'),
    (44, R, "UOI", 'if isinstance(kind, str):',
     'if not isinstance(kind, str):'),
    (45, R, "MCD", 'kind = kind.strip().lower()', 'kind = kind.lower()'),
    (46, R, "MCD", 'kind = kind.strip().lower()', 'kind = kind.strip()'),
    (47, R, "UOI", 'if kind not in TAX_EVENT_TYPES:',
     'if kind in TAX_EVENT_TYPES:'),
    (48, R, "SVR", 'return "TYPE_NOT_DATED", None',
     'return "TRANSACTION_INVALID", None'),
    (49, R, "SVR", 'parse_date(transaction.get("date"))',
     'parse_date(transaction.get("type"))'),
    (50, R, "ROR", 'if code != OK:\n        return code, None\n    price',
     'if code == OK:\n        return code, None\n    price'),
    (51, R, "SVR", 'return code, None\n    price',
     'return "DATE_INVALID", None\n    price'),
    (52, R, "SVR", 'price = transaction.get("price")',
     'price = transaction.get("amount")'),
    (53, R, "COR", 'kind == "sell" and (not is_finite_number(price)',
     'kind == "sell" or (not is_finite_number(price)'),
    (54, R, "ROR", 'if kind == "sell" and', 'if kind != "sell" and'),
    (55, R, "UOI", '(not is_finite_number(price)', '(is_finite_number(price)'),
    (56, R, "COR", 'not is_finite_number(price) or price <= 0',
     'not is_finite_number(price) and price <= 0'),
    (57, R, "ROR", 'price <= 0', 'price < 0'),
    (58, R, "ROR", 'price <= 0', 'price >= 0'),
    (59, R, "CRP", 'price <= 0', 'price <= 1'),
    (60, R, "SVR", 'find_holding(portfolio, transaction.get("symbol"))',
     'find_holding(portfolio, transaction.get("type"))'),
    (61, R, "ROR", 'transaction.get("symbol"))\n    if code != OK:',
     'transaction.get("symbol"))\n    if code == OK:'),
    (62, R, "SVR", 'return code, None\n    code, holding',
     'return "NOT_HELD", None\n    code, holding'),
    (63, R, "SVR", 'apply_transaction(portfolio, transaction)',
     'apply_transaction(portfolio, {})'),
    (64, R, "ROR", 'transaction)\n    if code != OK:',
     'transaction)\n    if code == OK:'),
    (65, R, "SVR", '"symbol": asset.symbol',
     '"symbol": transaction.get("symbol")'),
    (66, R, "SVR", '"type": kind', '"type": "sell"'),
    (67, R, "SVR", '"date": date', '"date": transaction.get("date")'),
    (68, R, "ROR", 'if kind == "sell":\n        record',
     'if kind != "sell":\n        record'),
    (69, R, "CRP", 'round(transaction["quantity"], 8)',
     'round(transaction["quantity"], 7)'),
    (70, R, "CRP", 'round(transaction["amount"], 8)',
     'round(transaction["amount"], 7)'),
    (71, R, "SVR", 'record["price"] = price', 'record["price"] = 0'),
    (72, R, "SVR", 'record["cost"] = asset.average_cost',
     'record["cost"] = price'),
    (73, R, "SVR", 'round(transaction["quantity"], 8)',
     'round(transaction["quantity"] * 2, 8)'),
    (74, R, "MCD", 'portfolio.transactions.append(record)', 'pass'),
    (75, R, "SVR", 'return OK, holding', 'return OK, None'),
    (76, R, "SVR", 'return OK, holding', 'return OK, asset'),
    (77, T, "ROR", 'if portfolio is None:', 'if portfolio is not None:'),
    (78, T, "SVR", 'parse_tax_year(tax_year)', 'parse_tax_year(2026)'),
    (79, T, "ROR", 'if code != OK:', 'if code == OK:'),
    (80, T, "SVR", 'return code, None\n    label',
     'return "NO_ACTIVITY", None\n    label'),
    (81, T, "ROR", 'event["date"] < start', 'event["date"] <= start'),
    (82, T, "ROR", 'event["date"] < start', 'event["date"] > start'),
    (83, T, "ROR", 'event["date"] > end', 'event["date"] >= end'),
    (84, T, "ROR", 'event["date"] > end', 'event["date"] < end'),
    (85, T, "COR", 'event["date"] < start or event["date"] > end',
     'event["date"] < start and event["date"] > end'),
    (86, T, "ROR", 'if event["type"] == "sell":',
     'if event["type"] != "sell":'),
    (87, T, "AOR", 'event["price"] * event["quantity"]',
     'event["price"] + event["quantity"]'),
    (88, T, "SVR", 'event["price"] * event["quantity"]',
     'event["cost"] * event["quantity"]'),
    (89, T, "CRP", 'round(event["price"] * event["quantity"], 2)',
     'round(event["price"] * event["quantity"], 1)'),
    (90, T, "AOR", 'event["cost"] * event["quantity"]',
     'event["cost"] / event["quantity"]'),
    (91, T, "SVR", 'event["cost"] * event["quantity"]',
     'event["price"] * event["quantity"]'),
    (92, T, "CRP", 'round(event["cost"] * event["quantity"], 2)',
     'round(event["cost"] * event["quantity"], 3)'),
    (93, T, "AOR", 'proceeds - cost', 'proceeds + cost'),
    (94, T, "CRP", 'round(proceeds - cost, 2)', 'round(proceeds - cost, 1)'),
    (95, T, "SVR", '"quantity": event["quantity"]',
     '"quantity": event["cost"]'),
    (96, T, "SVR", '"price": event["price"]', '"price": event["cost"]'),
    (97, T, "SVR", '"proceeds": proceeds', '"proceeds": cost'),
    (98, T, "SVR", '"gain": gain', '"gain": proceeds'),
    (99, T, "ROR", 'if gain > 0:', 'if gain >= 0:'),
    (100, T, "ROR", 'if gain > 0:', 'if gain < 0:'),
    (101, T, "AOR", 'gains += gain', 'gains -= gain'),
    (102, T, "ROR", 'elif gain < 0:', 'elif gain <= 0:'),
    (103, T, "SVR", 'elif gain < 0:', 'else:'),
    (104, T, "AOR", 'losses -= gain', 'losses += gain'),
    (105, T, "ROR", 'elif event["type"] == "dividend":',
     'elif event["type"] != "dividend":'),
    (106, T, "SVR", 'elif event["type"] == "dividend":', 'else:'),
    (107, T, "CRP", 'round(event["amount"], 2)', 'round(event["amount"], 1)'),
    (108, T, "COR", 'if not sales and not dividends:',
     'if not sales or not dividends:'),
    (109, T, "UOI", 'if not sales and', 'if sales and'),
    (110, T, "UOI", 'and not dividends:', 'and dividends:'),
    (111, T, "SVR", 'return "NO_ACTIVITY", None', 'return "NO_ACTIVITY", {}'),
    (112, T, "MCD", 'sales.sort(key=lambda row: (row["date"], row["symbol"]))',
     'pass'),
    (113, T, "SVR", 'sales.sort(key=lambda row: (row["date"], row["symbol"]))',
     'sales.sort(key=lambda row: (row["symbol"], row["date"]))'),
    (114, T, "SVR", 'sales.sort(key=lambda row: (row["date"], row["symbol"]))',
     'sales.sort(key=lambda row: row["date"])'),
    (115, T, "MCD",
     'dividends.sort(key=lambda row: (row["date"], row["symbol"]'
     '))',
     'pass'),
    (116, T, "SVR",
     'dividends.sort(key=lambda row: (row["date"], row["symbol"]'
     '))',
     'dividends.sort(key=lambda row: (row["symbol"], row["date"]'
     '))'),
    (117, T, "SVR",
     'dividends.sort(key=lambda row: (row["date"], row["symbol"]'
     '))',
     'dividends.sort(key=lambda row: row["date"])'),
    (118, T, "SVR", '"currency": portfolio.base_currency',
     '"currency": portfolio.name'),
    (119, T, "SVR", '"account_type": portfolio.account_type',
     '"account_type": portfolio.base_currency'),
    (120, T, "UOI", 'not in WRAPPER_ACCOUNTS', 'in WRAPPER_ACCOUNTS'),
    (121, T, "CRP", '"gains": round(gains, 2)', '"gains": round(gains, 1)'),
    (122, T, "SVR", '"losses": round(losses, 2)', '"losses": round(gains, 2)'),
    (123, T, "CRP", '"losses": round(losses, 2)',
     '"losses": round(losses, 1)'),
    (124, T, "AOR", 'round(gains - losses, 2)', 'round(gains + losses, 2)'),
    (125, T, "CRP", 'round(gains - losses, 2)', 'round(gains - losses, 1)'),
    (126, T, "CRP", 'round(sum(row["amount"] for row in dividends), 2)',
     'round(sum(row["amount"] for row in dividends), 1)'),
    (127, T, "SVR", '"tax_year": label', '"tax_year": start'),
    (128, T, "SVR", '"end": end', '"end": start'),
    (129, T, "SVR", 'label, start, end = span', 'label, end, start = span'),
]

# Numbers of mutants that no input can tell apart from the original.
EQUIVALENT = {
    40: 'portfolio is None on that line, so it is the same as None',
    51: 'parse_date has one error code, DATE_INVALID, so code is the same',
    99: 'a gain of 0 adds 0 to the total of gains',
    102: 'a gain of 0 takes 0 off the total of losses',
    103: 'a gain of 0 takes 0 off the total of losses',
}

INF = float("inf")
NAN = float("nan")

DATE_INPUTS = [
    None, 5, "", "2026-04-06", " 2026-04-06 ", "2026-04-06x",
    "x2026-04-06", "2026-05-011", "2026-5-01", "1999-12-31", "2000-01-01",
    "2100-12-31", "2101-01-01", "2026-02-30", "2026-04-31", "2026-13-01",
    "2026-00-10", "2026-04-00", "2026-12-31", "2024-02-29", "2026-05-11",
    "2026-02-31", "2026-11-12", "2100-02-29", "2026-06-30",
]
YEAR_INPUTS = [
    True, False, None, 2026.0, 2026.5, [], "", "abc", "2026", " 2026 ",
    "2026/27", "2026-27", " 2026/27 ", "2026/26", "2026/28", "2026/25",
    "2026/7", "2026/027", "20267", "2026 27", "1999", "2000", "2100",
    "2101", "1999/00", "2000/01", "2100/01", "2101/02", "2099/00",
    "2099-00", "2008/09", "2008-09", "2026/00", 2026, 1999, 2000, 2100,
    2101, 0, -5, 2008, 2099,
]

SALE = {"type": "sell", "date": "2026-05-01", "symbol": "VUSA",
        "quantity": 4, "price": 12.0}
PAYOUT = {"type": "dividend", "date": "2026-05-01", "symbol": "VUSA",
          "amount": 5.0}
# Setup (none, vusa or cash), transaction.
RECORD_INPUTS = [
    ("none", SALE), ("vusa", "sell"), ("vusa", ["sell"]), ("vusa", None),
    ("vusa", SALE), ("vusa", dict(SALE, type=" SELL ")),
    ("vusa", dict(SALE, type="Sell")), ("vusa", dict(SALE, type=" sell")),
    ("vusa", dict(SALE, type="buy")), ("vusa", dict(SALE, type=5)),
    ("vusa", dict(SALE, type=None)), ("vusa", dict(SALE, type="")),
    ("vusa", {"date": "2026-05-01", "symbol": "VUSA"}),
    ("vusa", dict(SALE, date=" 2026-05-01 ")),
    ("vusa", dict(SALE, date="2026-02-30")), ("vusa", dict(SALE, date=None)),
    ("vusa", dict(SALE, price=0)), ("vusa", dict(SALE, price=-1)),
    ("vusa", dict(SALE, price="12")), ("vusa", dict(SALE, price=None)),
    ("vusa", dict(SALE, price=True)), ("vusa", dict(SALE, price=NAN)),
    ("vusa", dict(SALE, price=INF)), ("vusa", dict(SALE, price=0.5)),
    ("vusa", dict(SALE, price=1)), ("vusa", dict(SALE, price=8.0)),
    ("vusa", dict(SALE, symbol=" vusa")),
    ("vusa", dict(SALE, symbol="AAPL")), ("vusa", dict(SALE, symbol=5)),
    ("vusa", dict(SALE, symbol=None)), ("vusa", dict(SALE, quantity=11)),
    ("vusa", dict(SALE, quantity=10)),
    ("vusa", dict(SALE, quantity=0.12345678)),
    ("vusa", dict(SALE, quantity=0)), ("vusa", dict(SALE, quantity="4")),
    ("vusa", PAYOUT), ("vusa", dict(PAYOUT, type="DIVIDEND ")),
    ("vusa", dict(PAYOUT, amount=0)),
    ("vusa", dict(PAYOUT, amount=0.12345678)),
    ("vusa", dict(PAYOUT, amount="5")),
    ("vusa", dict(PAYOUT, symbol="AAPL")), ("vusa", dict(PAYOUT, symbol=5)),
    ("vusa", dict(PAYOUT, symbol=" vusa")),
    ("vusa", dict(PAYOUT, date="2026-02-30")),
    ("vusa", dict(PAYOUT, price=-1)),
    ("cash", dict(PAYOUT, symbol="CASH")), ("cash", PAYOUT),
]


def event(day, kind, symbol, *numbers):
    """Return a record: a sale (quantity, price, cost) or a dividend."""
    if kind == "sell":
        quantity, price, cost = numbers
        return {"date": day, "type": "sell", "symbol": symbol,
                "quantity": quantity, "price": price, "cost": cost}
    return {"date": day, "type": "dividend", "symbol": symbol,
            "amount": numbers[0]}


GAIN = event("2026-05-01", "sell", "VUSA", 4, 12.0, 8.0)
LOSS = event("2026-06-10", "sell", "AAPL", 2, 90.0, 100.0)
EVEN = event("2026-07-01", "sell", "GILT", 1, 8.0, 8.0)
ODD_COST = event("2026-08-01", "sell", "BP", 3, 3.5, 3.333)
PENNIES = event("2026-08-02", "sell", "TSCO", 1, 8.05, 8.0)
SMALL_LOSS = event("2026-08-03", "sell", "ULVR", 1, 7.95, 8.0)
PAYOUT_ONE = event("2027-01-15", "dividend", "VUSA", 12.25)
PAYOUT_TWO = event("2026-09-01", "dividend", "AAPL", 3.5)
GIFT = {"date": "2026-06-01", "type": "gift", "symbol": "VUSA"}
# Account, records, tax year.
REPORT_INPUTS = [
    ("GIA", [], 2026), ("GIA", [GAIN], 2026), ("ISA", [GAIN], "2026/27"),
    ("SIPP", [LOSS], 2026), ("JISA", [EVEN], 2026),
    ("GIA", [GAIN, LOSS, EVEN], 2026), ("GIA", [LOSS, GAIN], 2026),
    ("GIA", [ODD_COST], 2026), ("GIA", [PENNIES], 2026),
    ("GIA", [SMALL_LOSS], 2026), ("GIA", [PENNIES, SMALL_LOSS], 2026),
    ("GIA", [PAYOUT_ONE], 2026), ("GIA", [PAYOUT_ONE, PAYOUT_TWO], 2026),
    ("GIA", [GAIN, PAYOUT_ONE], 2026), ("GIA", [GAIN, GIFT], 2026),
    ("GIA", [GIFT], 2026), ("GIA", [GAIN, LOSS, PAYOUT_ONE], 2025),
    ("GIA", [GAIN, LOSS, PAYOUT_ONE], 2027), ("GIA", [GAIN], "x"),
    ("GIA", [GAIN], 1800),
    ("GIA", [event("2026-04-05", "sell", "A", 1, 20.0, 8.0)], 2026),
    ("GIA", [event("2026-04-06", "sell", "A", 1, 20.0, 8.0)], 2026),
    ("GIA", [event("2027-04-05", "sell", "A", 1, 20.0, 8.0)], 2026),
    ("GIA", [event("2027-04-06", "sell", "A", 1, 20.0, 8.0)], 2026),
    ("GIA", [event("2026-04-06", "dividend", "A", 5.0)], 2026),
    ("GIA", [event("2027-04-05", "dividend", "A", 5.0)], 2026),
    ("GIA", [event("2026-04-05", "dividend", "A", 5.0)], 2026),
    ("GIA", [event("2027-04-06", "dividend", "A", 5.0)], 2026),
    ("GIA", [event("2026-04-05", "sell", "A", 1, 20.0, 8.0),
             event("2027-04-06", "dividend", "A", 5.0)], 2026),
    ("GIA", [event("2026-05-01", "sell", "B", 1, 12.0, 8.0),
             event("2026-05-01", "sell", "A", 1, 12.0, 8.0)], 2026),
    ("GIA", [event("2026-05-02", "sell", "A", 1, 12.0, 8.0),
             event("2026-05-01", "sell", "B", 1, 12.0, 8.0)], 2026),
    ("GIA", [event("2026-05-01", "dividend", "B", 2.0),
             event("2026-05-01", "dividend", "A", 3.0)], 2026),
    ("GIA", [event("2026-05-02", "dividend", "A", 2.0),
             event("2026-05-01", "dividend", "B", 3.0)], 2026),
]


def build(setup):
    """Return the portfolio that a setup name describes."""
    if setup == "none":
        return None
    portfolio = Portfolio("Main", "GIA", "GBP")
    portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 8.0)
    if setup == "cash":
        portfolio.holdings["CASH"] = Holding("CASH", "cash", 20, 1.0)
    return portfolio


def build_report_portfolio(account, records):
    """Return a portfolio whose log holds the records."""
    portfolio = Portfolio("Growth", account, "USD")
    portfolio.transactions = [dict(record) for record in records]
    return portfolio


def safe(call):
    """Return the result of call(), or the name of the error it raises."""
    try:
        return call()
    except (TypeError, AttributeError, ValueError, OverflowError,
            ZeroDivisionError, KeyError, IndexError) as error:
        return type(error).__name__


def summary(name, function, case):
    """Return the result of the function for one input, with the state of
    the portfolio that it leaves behind."""
    if name in (D, Y):
        return safe(lambda: function(case))
    if name == R:
        setup, transaction = case
        portfolio = build(setup)
        result = safe(lambda: function(portfolio, transaction))
        if portfolio is None:
            return result
        return (result, [dict(r) for r in portfolio.transactions],
                {k: (h.quantity, h.average_cost)
                 for k, h in portfolio.holdings.items()})
    account, records, year = case
    return safe(lambda: function(
        build_report_portfolio(account, records), year))


INPUTS = {D: DATE_INPUTS, Y: YEAR_INPUTS, R: RECORD_INPUTS, T: REPORT_INPUTS}


def make_mutant(name, original, mutated):
    """Return the function with one piece of code replaced."""
    source = inspect.getsource(getattr(portfolio_module, name))
    if source.count(original) != 1:
        raise AssertionError("Expected one match for: " + original)
    namespace = dict(vars(portfolio_module))
    exec(source.replace(original, mutated), namespace)
    return namespace[name]


def is_killed(name, mutant):
    """Return True if any input separates the mutant from the original."""
    original = getattr(portfolio_module, name)
    return any(summary(name, mutant, case) != summary(name, original, case)
               for case in INPUTS[name])


NAMES = {"D": D, "Y": Y, "R": R, "T": T}


class TestMutation(unittest.TestCase):
    """Runs every mutant against the test inputs."""

    def test_original_functions_give_the_expected_results(self):
        """Sanity check of some inputs on the original functions."""
        self.assertEqual(("OK", "2026-04-06"),
                         portfolio_module.parse_date(" 2026-04-06 "))
        self.assertEqual(
            ("OK", ("2026/27", "2026-04-06", "2027-04-05")),
            portfolio_module.parse_tax_year("2026-27"))
        result, records, holdings = summary(
            R, portfolio_module.record_dated_transaction, ("vusa", SALE))
        self.assertEqual(("OK", 6), (result[0], result[1].quantity))
        self.assertEqual(1, len(records))
        self.assertEqual((6, 8.0), holdings["VUSA"])
        code, report = summary(
            T, portfolio_module.tax_year_report,
            ("GIA", [GAIN, LOSS, PAYOUT_ONE], 2026))
        self.assertEqual(("OK", 16.0, 20.0, -4.0, 12.25), (
            code, report["gains"], report["losses"], report["net_gain"],
            report["dividend_total"]))

    def test_every_mutant_is_killed(self):
        """Mutation score is 100%: all non-equivalent mutants are killed."""
        survivors = []
        for number, name, operator, original, mutated in MUTANTS:
            if number in EQUIVALENT:
                continue
            with self.subTest(mutant=number, operator=operator):
                if not is_killed(name, make_mutant(name, original, mutated)):
                    survivors.append(number)
        self.assertEqual([], survivors)

    def test_equivalent_mutants_really_are_equivalent(self):
        """No input separates an equivalent mutant from the original."""
        for number, name, _, original, mutated in MUTANTS:
            if number in EQUIVALENT:
                with self.subTest(mutant=number):
                    self.assertFalse(
                        is_killed(name, make_mutant(name, original, mutated)))

    def test_score(self):
        """Killed / (total - equivalent) must be 1."""
        killed = sum(
            1 for number, name, _, original, mutated in MUTANTS
            if number not in EQUIVALENT
            and is_killed(name, make_mutant(name, original, mutated)))
        self.assertEqual(len(MUTANTS) - len(EQUIVALENT), killed)


if __name__ == "__main__":
    unittest.main()
