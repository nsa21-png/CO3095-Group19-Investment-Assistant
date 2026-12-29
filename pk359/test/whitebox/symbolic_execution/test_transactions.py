"""White-box tests: symbolic execution.

Tool: unittest, with path conditions worked out by hand. Each function is
run with symbols for its inputs. Every decision splits the path in two
(yes branch first), and the path condition of each leaf is solved to give a
real input. Compound decisions are treated as one decision ("the amount is
not valid" is not finite or not above 0). The test then runs every solution
and traces it with sys.settrace, to show that each path runs a different
series of lines and that the number of paths found is the number of
different traces (one exception, explained under is_finite_number).

is_finite_number (V the value)
  V is a bool or not a number
  |-- yes: V is a bool or V is not an int or float
  |   `-- Path 1 (False). A bool and a non-number take the same lines.
  `-- no: math.isfinite(V) raises OverflowError
      |-- yes: Path 2 (False)
      `-- no: V is finite
          |-- yes: Path 3 (True)
          `-- no: Path 4 (False)
  The decision "V is finite" is made inside math.isfinite, not by a line of
  is_finite_number. Paths 3 and 4 therefore run the same lines, and the
  function has 4 paths but 3 different traces.

find_holding (P portfolio, S symbol, H the holdings)
  P is None
  |-- yes: Path 1 NO_PORTFOLIO
  `-- no: S is not text
      |-- yes: Path 2 SYMBOL_NOT_TEXT
      `-- no: S (trimmed, capitals) is not in H
          |-- yes: Path 3 NOT_HELD
          `-- no: Path 4 OK

change_cash (P portfolio, A amount, C the CASH holding or None, n holdings)
  P is None                           yes: Path 1 NO_PORTFOLIO
  A is not finite                     yes: Path 2 AMOUNT_INVALID
  A rounds to 0 or |A| > 10 ** 12     yes: Path 3 AMOUNT_INVALID
  C is held and is not cash           yes: Path 4 ASSET_TYPE_CONFLICT
  C is None
  |-- yes: A < 0
  |   |-- yes: Path 5 INSUFFICIENT_CASH
  |   `-- no: n >= 50
  |       |-- yes: Path 6 HOLDING_LIMIT
  |       `-- no: C is created, total = A. Total is above 0, so
  |               "total < 0" and "total = 0" are false: Path 7 OK, new cash
  `-- no: total = C + A
      |-- total < 0: Path 8 INSUFFICIENT_CASH
      `-- total >= 0: total = 0
          |-- yes: Path 9 OK, the holding is removed
          `-- no: Path 10 OK, cash changed
  (After a new CASH holding is made, total < 0 and total = 0 cannot be true,
  because A >= 0.00000001, so no path goes there.)

sell_holding (P, S, Q quantity, H the holding found)
  lookup of S fails                   yes: Path 1 (NO_PORTFOLIO, SYMBOL_NOT_
                                      TEXT or NOT_HELD)
  Q is not valid                      yes: Path 2 QUANTITY_INVALID
  H is cash                           yes: Path 3 USE_WITHDRAWAL
  H is a bond and Q is a fraction     yes: Path 4 BOND_WHOLE_UNITS
  held - Q < 0                        yes: Path 5 INSUFFICIENT_QUANTITY
  held - Q = 0
  |-- yes: Path 6 OK, the holding is removed
  `-- no: Path 7 OK, part sold

apply_transaction (P, T transaction, K the kind of T)
  P is None                           yes: Path 1 NO_PORTFOLIO
  T is not a dict                     yes: Path 2 TRANSACTION_INVALID
  K is not text                       yes: Path 3 TYPE_INVALID
  K is not a known type               yes: Path 4 TYPE_INVALID
  K = buy
  |-- yes: asset type is cash
  |   |-- yes: Path 5 USE_DEPOSIT
  |   `-- no: Path 6 (the result of add_holding)
  `-- no: K = sell
      |-- yes: Path 7 (the result of sell_holding)
      `-- no: K = dividend
          |-- yes: lookup fails
          |   |-- yes: Path 8 (code from find_holding)
          |   `-- no: the holding is cash
          |       |-- yes: Path 9 DIVIDEND_ON_CASH
          |       `-- no: amount is not valid
          |           |-- yes: Path 10 AMOUNT_INVALID
          |           `-- no: Path 11 (K is not withdrawal, change_cash)
          `-- no (deposit or withdrawal): amount is not valid
              |-- yes: Path 12 AMOUNT_INVALID
              `-- no: K = withdrawal
                  |-- yes: Path 13 (change_cash, negative amount)
                  `-- no: Path 14 (change_cash, positive amount)
  There is no infeasible path: dividend and withdrawal are different
  kinds, so "dividend, then withdrawal" is not a path at all.
"""

import sys
import unittest

from investment_assistant import portfolio as portfolio_module
from investment_assistant.portfolio import Holding, Portfolio


def make_portfolio(setup):
    """Return a GBP portfolio set up as the path needs."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    held = {
        "vusa": [("VUSA", "etf", 10, 10.0)],
        "bond": [("GILT", "bond", 5, 100.0)],
        "cash": [("CASH", "cash", 100, 1.0)],
        "cash_and_vusa": [("CASH", "cash", 100, 1.0),
                          ("VUSA", "etf", 10, 10.0)],
        "cash_stock": [("CASH", "stock", 100, 1.0)],
    }.get(setup, [])
    for symbol, asset_type, quantity, cost in held:
        portfolio.holdings[symbol] = Holding(
            symbol, asset_type, quantity, cost)
    if setup == "fifty":
        for index in range(50):
            portfolio.holdings["S" + str(index)] = Holding(
                "S" + str(index), "stock", 1, 1.0)
    return portfolio


def build_call(name, setup, arguments):
    """Return the arguments for one call, with a fresh portfolio."""
    if name == "is_finite_number":
        return arguments
    portfolio = None if setup == "none" else make_portfolio(setup)
    return (portfolio,) + arguments


def trace(name, setup, arguments):
    """Run the function and return (result, lines run inside it).

    The function is first run once without the trace. A coverage tool
    (coverage.py) cannot see the lines that run under sys.settrace, so this
    run is the one it counts. The tracer that was set before the call is
    put back afterwards, so coverage.py keeps working for the tests that
    follow.
    """
    function = getattr(portfolio_module, name)
    function(*build_call(name, setup, arguments))
    call = build_call(name, setup, arguments)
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


# Path, setup, arguments after the portfolio, expected result. For the
# functions that return (code, holding) the expectation is (code, quantity)
# with None when there is no holding.
FINITE = [
    (1, "-", (True,), False), (2, "-", (10 ** 400,), False),
    (3, "-", (2.5,), True), (4, "-", (float("nan"),), False),
]
FIND = [
    (1, "none", ("VUSA",), ("NO_PORTFOLIO", None)),
    (2, "vusa", (5,), ("SYMBOL_NOT_TEXT", None)),
    (3, "vusa", ("AAPL",), ("NOT_HELD", None)),
    (4, "vusa", (" vusa",), ("OK", 10)),
]
CASH = [
    (1, "none", (5,), ("NO_PORTFOLIO", None)),
    (2, "empty", (None,), ("AMOUNT_INVALID", None)),
    (3, "empty", (0,), ("AMOUNT_INVALID", None)),
    (4, "cash_stock", (5,), ("ASSET_TYPE_CONFLICT", None)),
    (5, "empty", (-5,), ("INSUFFICIENT_CASH", None)),
    (6, "fifty", (5,), ("HOLDING_LIMIT", None)),
    (7, "empty", (5,), ("OK", 5)),
    (8, "cash", (-101,), ("INSUFFICIENT_CASH", None)),
    (9, "cash", (-100,), ("OK", 0)),
    (10, "cash", (25,), ("OK", 125)),
]
SELL = [
    (1, "none", ("VUSA", 1), ("NO_PORTFOLIO", None)),
    (2, "vusa", ("VUSA", 0), ("QUANTITY_INVALID", None)),
    (3, "cash", ("CASH", 1), ("USE_WITHDRAWAL", None)),
    (4, "bond", ("GILT", 2.5), ("BOND_WHOLE_UNITS", None)),
    (5, "vusa", ("VUSA", 11), ("INSUFFICIENT_QUANTITY", None)),
    (6, "vusa", ("VUSA", 10), ("OK", 0)),
    (7, "vusa", ("VUSA", 4), ("OK", 6)),
]
BUY = {"type": "buy", "symbol": "NEW", "asset_type": "stock",
       "quantity": 2, "price": 3.0}
APPLY = [
    (1, "none", ({"type": "deposit", "amount": 5},),
     ("NO_PORTFOLIO", None)),
    (2, "empty", ("deposit",), ("TRANSACTION_INVALID", None)),
    (3, "empty", ({"type": 5},), ("TYPE_INVALID", None)),
    (4, "empty", ({"type": "gift"},), ("TYPE_INVALID", None)),
    (5, "empty", (dict(BUY, asset_type="cash"),), ("USE_DEPOSIT", None)),
    (6, "empty", (BUY,), ("OK", 2)),
    (7, "vusa", ({"type": "sell", "symbol": "VUSA", "quantity": 4},),
     ("OK", 6)),
    (8, "vusa", ({"type": "dividend", "symbol": "AAPL", "amount": 5},),
     ("NOT_HELD", None)),
    (9, "cash", ({"type": "dividend", "symbol": "CASH", "amount": 5},),
     ("DIVIDEND_ON_CASH", None)),
    (10, "vusa", ({"type": "dividend", "symbol": "VUSA", "amount": 0},),
     ("AMOUNT_INVALID", None)),
    (11, "vusa", ({"type": "dividend", "symbol": "VUSA", "amount": 5},),
     ("OK", 5)),
    (12, "empty", ({"type": "deposit", "amount": 0},),
     ("AMOUNT_INVALID", None)),
    (13, "cash", ({"type": "withdrawal", "amount": 30},), ("OK", 70)),
    (14, "empty", ({"type": "deposit", "amount": 30},), ("OK", 30)),
]
TABLES = {
    "is_finite_number": FINITE, "find_holding": FIND, "change_cash": CASH,
    "sell_holding": SELL, "apply_transaction": APPLY,
}


def outcome(result):
    """Reduce a (code, holding) result to (code, quantity)."""
    if isinstance(result, bool):
        return result
    code, holding = result
    return code, None if holding is None else holding.quantity


class TestSymbolicExecution(unittest.TestCase):
    """One case for each path in the symbolic trees."""

    def test_every_path_gives_the_expected_result(self):
        for name, table in TABLES.items():
            for path, setup, arguments, expected in table:
                with self.subTest(function=name, path=path):
                    result, _ = trace(name, setup, arguments)
                    self.assertEqual(expected, outcome(result))

    def test_every_path_runs_a_different_series_of_lines(self):
        """The number of different traces is the number of paths."""
        counts = {
            "is_finite_number": 4, "find_holding": 4, "change_cash": 10,
            "sell_holding": 7, "apply_transaction": 14}
        different = dict(counts, is_finite_number=3)
        for name, table in TABLES.items():
            with self.subTest(function=name):
                traces = {
                    trace(name, setup, arguments)[1]
                    for _, setup, arguments, _ in table}
                self.assertEqual(counts[name], len(table))
                self.assertEqual(different[name], len(traces))

    def test_the_new_cash_holding_never_ends_below_or_at_zero(self):
        """The infeasible part of change_cash: a new CASH holding."""
        for amount in (1e-8, 0.5, 100, 10 ** 12):
            with self.subTest(amount=amount):
                portfolio = Portfolio("Main", "GIA", "GBP")
                code, cash = portfolio_module.change_cash(portfolio, amount)
                self.assertEqual("OK", code)
                self.assertGreater(cash.quantity, 0)
                self.assertIn("CASH", portfolio.holdings)


if __name__ == "__main__":
    unittest.main()
