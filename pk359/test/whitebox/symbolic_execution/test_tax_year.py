"""White-box tests: symbolic execution (user story #16).

Tool: unittest, with sys.settrace to show which lines each test runs. The
path trees below were made by hand: each decision splits a path, and the
path condition is the list of choices taken. One test input is solved for
each path. The tests check the result of every path, and the traces show
that the paths that are said to differ really run different lines.

parse_date (T the text)
  T is not text
  |-- yes: Path 1 DATE_INVALID
  `-- no: T (trimmed) is not YYYY-MM-DD
      |-- yes: Path 2 DATE_INVALID
      `-- no: the year Y is below 2000 or above 2100
          |-- yes: Path 3 (Y < 2000) and Path 4 (Y > 2100), DATE_INVALID
          `-- no: the day is not in the month
              |-- yes: Path 5 DATE_INVALID
              `-- no: Path 6 OK
  "Y < 2000 or Y > 2100" is one line, so Paths 3 and 4 run the same lines:
  6 paths, 5 different traces.

parse_tax_year (V the value)
  V is a bool
  |-- yes: Path 1 TAX_YEAR_INVALID
  `-- no: V is text
      |-- yes: V (trimmed) is not YYYY or YYYY/YY or YYYY-YY
      |   |-- yes: Path 2 TAX_YEAR_INVALID
      |   `-- no: a second year is written
      |       |-- no: the year Y is out of range
      |       |   |-- yes: Path 6 TAX_YEAR_INVALID
      |       |   `-- no: Path 4 OK
      |       `-- yes: the second year is not (Y + 1) % 100
      |           |-- yes: Path 3 TAX_YEAR_INVALID
      |           `-- no: Y is out of range
      |               |-- yes: Path 7 TAX_YEAR_INVALID
      |               `-- no: Path 5 OK
      `-- no: V is a whole number
          |-- yes: Y is out of range
          |   |-- yes: Path 9 TAX_YEAR_INVALID
          |   `-- no: Path 8 OK
          `-- no: Path 10 TAX_YEAR_INVALID
  The second part of the "if" that checks the second year is on its own
  line, so it only runs when a second year is written.
  10 paths, 10 different traces.

record_dated_transaction (P portfolio, T transaction, K the type)
  P is None                           yes: Path 1 NO_PORTFOLIO
  T is not a dict                     yes: Path 2 TRANSACTION_INVALID
  K is text                           no: Path 3 TYPE_NOT_DATED
  K (trimmed, lower case) is not sell or dividend
                                      yes: Path 4 TYPE_NOT_DATED
  the date is not valid               yes: Path 5 DATE_INVALID
  K = sell and the price is not a finite number above 0
                                      yes: Path 6 (price not a number) and
                                      Path 7 (price 0 or less) PRICE_INVALID
  the lookup of the symbol fails      yes: Path 8 (NOT_HELD ...)
  apply_transaction fails             yes: Path 9 (a sale, for example
                                      INSUFFICIENT_QUANTITY) and Path 10 (a
                                      dividend, for example
                                      DIVIDEND_ON_CASH)
  K = sell
  |-- yes: Path 11 OK, a record of the sale is kept
  `-- no: Path 12 OK, a record of the dividend is kept
  "not finite or <= 0" is one line, and so is "apply failed", so Paths 6
  and 7 run the same lines, and so do Paths 9 and 10: 12 paths, 10 traces.
  A dividend whose symbol is not held takes Path 8, like a sale.

tax_year_report (P portfolio, Y tax year, E each record of the log)
  P is None                           yes: Path 1 NO_PORTFOLIO
  Y is not a tax year                 yes: Path 2 TAX_YEAR_INVALID
  for each E: E is before the start or after the end
  |-- yes: skipped (Path 4 before the start, Path 5 after the end)
  `-- no: E is a sale
      |-- yes: gain > 0   (Path 7)
      |        gain < 0   (Path 8)
      |        gain = 0   (Path 9)
      `-- no: E is a dividend
          |-- yes: (Path 10)
          `-- no: E is ignored (Path 6)
  after the loop: no sale and no dividend
  |-- yes: Paths 3, 4, 5 and 6 NO_ACTIVITY (Path 3: no records at all)
  `-- no: Paths 7 to 10, and Path 11 (a sale and a dividend), OK
  Paths 4 and 5 are the same decision on one line, so they run the same
  lines: 11 paths, 10 traces.
"""

import copy
import sys
import unittest

from investment_assistant import portfolio as portfolio_module
from investment_assistant.portfolio import Holding, Portfolio


def trace(function, call):
    """Run the function and return (result, lines run inside it).

    The function is first run once without the trace, on a copy of the
    arguments. A coverage tool (coverage.py) cannot see the lines that run
    under sys.settrace, so this run is the one it counts. The tracer that
    was set before the call is put back afterwards, so coverage.py keeps
    working for the tests that follow.
    """
    function(*copy.deepcopy(call))
    lines = []

    def local(frame, event, arg):
        if event == "line":
            lines.append(frame.f_lineno)
        return local

    def tracer(frame, event, arg):
        if event == "call" and frame.f_code is function.__code__:
            return local
        return None

    previous = sys.gettrace()
    sys.settrace(tracer)
    try:
        result = function(*call)
    finally:
        sys.settrace(previous)
    return result, tuple(lines)


def portfolio_of(setup, log=()):
    """Return the portfolio that a setup name describes."""
    if setup == "none":
        return None
    portfolio = Portfolio("Main", "GIA", "GBP")
    if setup in ("vusa", "cash"):
        portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 8.0)
    if setup == "cash":
        portfolio.holdings["CASH"] = Holding("CASH", "cash", 20, 1.0)
    portfolio.transactions = [dict(record) for record in log]
    return portfolio


def run_date(text):
    """Run parse_date."""
    return trace(portfolio_module.parse_date, (text,))


def run_year(value):
    """Run parse_tax_year."""
    return trace(portfolio_module.parse_tax_year, (value,))


def run_record(setup, transaction):
    """Run record_dated_transaction on a new portfolio."""
    return trace(portfolio_module.record_dated_transaction,
                 (portfolio_of(setup), transaction))


def run_report(setup, year, log=()):
    """Run tax_year_report on a new portfolio."""
    return trace(portfolio_module.tax_year_report,
                 (portfolio_of(setup, log), year))


def record_outcome(setup, transaction):
    """Return (code, units of the holding, records kept) of a record run."""
    portfolio = portfolio_of(setup)
    code, holding = portfolio_module.record_dated_transaction(
        portfolio, transaction)
    return (code, None if holding is None else holding.quantity,
            None if portfolio is None else len(portfolio.transactions))


def report_outcome(result):
    """Reduce a result to (code, gains, losses, net, dividends, rows)."""
    code, report = result
    if report is None:
        return (code, None, None, None, None, None)
    return (code, report["gains"], report["losses"], report["net_gain"],
            report["dividend_total"],
            (len(report["sales"]), len(report["dividends"])))


SALE = {"type": "sell", "date": "2026-05-01", "symbol": "VUSA",
        "quantity": 4, "price": 12.0}
DIVIDEND = {"type": "dividend", "date": "2026-05-01", "symbol": "VUSA",
            "amount": 5.0}

# Path, text, expected result.
DATE_PATHS = [
    (1, 20260406, ("DATE_INVALID", None)),
    (2, "6 April 2026", ("DATE_INVALID", None)),
    (3, "1999-04-06", ("DATE_INVALID", None)),
    (4, "2101-04-06", ("DATE_INVALID", None)),
    (5, "2026-02-30", ("DATE_INVALID", None)),
    (6, " 2026-04-06", ("OK", "2026-04-06")),
]
SPAN = ("2026/27", "2026-04-06", "2027-04-05")
# Path, value, expected result.
YEAR_PATHS = [
    (1, True, ("TAX_YEAR_INVALID", None)),
    (2, "abc", ("TAX_YEAR_INVALID", None)),
    (3, "2026/28", ("TAX_YEAR_INVALID", None)),
    (4, "2026", ("OK", SPAN)),
    (5, "2026/27", ("OK", SPAN)),
    (6, "1999", ("TAX_YEAR_INVALID", None)),
    (7, "1999/00", ("TAX_YEAR_INVALID", None)),
    (8, 2026, ("OK", SPAN)),
    (9, 2101, ("TAX_YEAR_INVALID", None)),
    (10, 2026.5, ("TAX_YEAR_INVALID", None)),
]
# Path, portfolio, transaction, expected (code, units, records kept).
RECORD_PATHS = [
    (1, "none", SALE, ("NO_PORTFOLIO", None, None)),
    (2, "vusa", "sell", ("TRANSACTION_INVALID", None, 0)),
    (3, "vusa", dict(SALE, type=5), ("TYPE_NOT_DATED", None, 0)),
    (4, "vusa", dict(SALE, type="buy"), ("TYPE_NOT_DATED", None, 0)),
    (5, "vusa", dict(SALE, date="2026-02-30"), ("DATE_INVALID", None, 0)),
    (6, "vusa", dict(SALE, price="12"), ("PRICE_INVALID", None, 0)),
    (7, "vusa", dict(SALE, price=0), ("PRICE_INVALID", None, 0)),
    (8, "vusa", dict(SALE, symbol="AAPL"), ("NOT_HELD", None, 0)),
    (9, "vusa", dict(SALE, quantity=11),
     ("INSUFFICIENT_QUANTITY", None, 0)),
    (10, "cash", dict(DIVIDEND, symbol="CASH"),
     ("DIVIDEND_ON_CASH", None, 0)),
    (11, "vusa", SALE, ("OK", 6, 1)),
    (12, "vusa", DIVIDEND, ("OK", 5.0, 1)),
]
BEFORE = {"date": "2026-04-05", "type": "sell", "symbol": "VUSA",
          "quantity": 1, "price": 20.0, "cost": 8.0}
AFTER = {"date": "2027-04-06", "type": "dividend", "symbol": "VUSA",
         "amount": 9.0}
GIFT = {"date": "2026-06-01", "type": "gift", "symbol": "VUSA"}
GAIN = {"date": "2026-05-01", "type": "sell", "symbol": "VUSA",
        "quantity": 4, "price": 12.0, "cost": 8.0}
LOSS = dict(GAIN, price=6.0)
EVEN = dict(GAIN, price=8.0)
PAYOUT = {"date": "2027-01-15", "type": "dividend", "symbol": "VUSA",
          "amount": 12.5}
# Path, tax year, records, expected
# (code, gains, losses, net, dividends, (sales, dividends)).
REPORT_PATHS = [
    (1, "none", "2026/27", [],
     ("NO_PORTFOLIO", None, None, None, None, None)),
    (2, "empty", "2026/99", [],
     ("TAX_YEAR_INVALID", None, None, None, None, None)),
    (3, "empty", "2026/27", [],
     ("NO_ACTIVITY", None, None, None, None, None)),
    (4, "empty", 2026, [BEFORE],
     ("NO_ACTIVITY", None, None, None, None, None)),
    (5, "empty", 2026, [AFTER],
     ("NO_ACTIVITY", None, None, None, None, None)),
    (6, "empty", 2026, [GIFT],
     ("NO_ACTIVITY", None, None, None, None, None)),
    (7, "empty", 2026, [GAIN], ("OK", 16.0, 0.0, 16.0, 0.0, (1, 0))),
    (8, "empty", 2026, [LOSS], ("OK", 0.0, 8.0, -8.0, 0.0, (1, 0))),
    (9, "empty", 2026, [EVEN], ("OK", 0.0, 0.0, 0.0, 0.0, (1, 0))),
    (10, "empty", 2026, [PAYOUT], ("OK", 0.0, 0.0, 0.0, 12.5, (0, 1))),
    (11, "empty", 2026, [GAIN, PAYOUT],
     ("OK", 16.0, 0.0, 16.0, 12.5, (1, 1))),
]


class TestSymbolicExecution(unittest.TestCase):
    """One case for each path in the symbolic trees."""

    def test_every_parse_date_path_gives_the_expected_result(self):
        for path, text, expected in DATE_PATHS:
            with self.subTest(path=path):
                self.assertEqual(expected, run_date(text)[0])

    def test_every_parse_tax_year_path_gives_the_expected_result(self):
        for path, value, expected in YEAR_PATHS:
            with self.subTest(path=path):
                self.assertEqual(expected, run_year(value)[0])

    def test_every_record_path_gives_the_expected_result(self):
        for path, setup, transaction, expected in RECORD_PATHS:
            with self.subTest(path=path):
                run_record(setup, transaction)
                self.assertEqual(
                    expected, record_outcome(setup, transaction))

    def test_every_report_path_gives_the_expected_result(self):
        for path, setup, year, log, expected in REPORT_PATHS:
            with self.subTest(path=path):
                result, _ = run_report(setup, year, log)
                self.assertEqual(expected, report_outcome(result))

    def test_parse_date_has_6_paths_and_5_traces(self):
        traces = {run_date(text)[1] for _, text, _ in DATE_PATHS}
        self.assertEqual((6, 5), (len(DATE_PATHS), len(traces)))

    def test_parse_tax_year_has_10_paths_and_10_traces(self):
        traces = {run_year(value)[1] for _, value, _ in YEAR_PATHS}
        self.assertEqual((10, 10), (len(YEAR_PATHS), len(traces)))

    def test_record_has_12_paths_and_10_traces(self):
        traces = {run_record(setup, transaction)[1]
                  for _, setup, transaction, _ in RECORD_PATHS}
        self.assertEqual((12, 10), (len(RECORD_PATHS), len(traces)))

    def test_report_has_11_paths_and_10_traces(self):
        traces = {run_report(setup, year, log)[1]
                  for _, setup, year, log, _ in REPORT_PATHS}
        self.assertEqual((11, 10), (len(REPORT_PATHS), len(traces)))

    def test_paths_that_share_a_trace_are_the_ones_the_trees_name(self):
        by_trace = {}
        for path, text, _ in DATE_PATHS:
            by_trace.setdefault(("date", run_date(text)[1]), []).append(path)
        for path, setup, transaction, _ in RECORD_PATHS:
            by_trace.setdefault(
                ("record", run_record(setup, transaction)[1]),
                []).append(path)
        for path, setup, year, log, _ in REPORT_PATHS:
            by_trace.setdefault(
                ("report", run_report(setup, year, log)[1]),
                []).append(path)
        shared = sorted(group for group in by_trace.values()
                        if len(group) > 1)
        self.assertEqual([[3, 4], [4, 5], [6, 7], [9, 10]], shared)


if __name__ == "__main__":
    unittest.main()
