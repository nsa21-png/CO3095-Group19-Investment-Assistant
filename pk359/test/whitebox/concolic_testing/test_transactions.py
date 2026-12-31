"""White-box tests: concolic testing.

Tool: unittest, with constraints negated and solved by hand. Each function
is run with real inputs while its path condition is recorded. One
constraint is then negated and solved to give an input for a new path. The
search stops when every constraint of every run has been negated or has no
solution. The tests run every input, compare the result with the one the
solver expects, and trace each run with sys.settrace to show that every run
reaches a path that no earlier run reached.

The runs are numbered in the order they were found. Run 1 is the starting
input. Each later run negates one constraint of an earlier run, starting
with the last constraint (the deepest decision first).

is_finite_number   start: 5
  c1 V is an int or float and not a bool
  c2 isfinite does not overflow         c3 V is finite
  Run 1 start: 5 -> True
  Run 2 negate c3: V = infinity -> False
  Run 3 negate c2: V = 10 ** 400 -> False
  Run 4 negate c1: V = "5" (or True) -> False
  A run is a new path when it has new lines or a new result: run 2 runs
  the same lines as run 1 (math.isfinite decides) but gives another result.

find_holding   start: VUSA held, S = "VUSA"
  c1 P is not None   c2 S is text   c3 S is held
  Run 1 start -> OK                 Run 2 negate c3: S = "AAPL" -> NOT_HELD
  Run 3 negate c2: S = 5 -> SYMBOL_NOT_TEXT
  Run 4 negate c1: P = None -> NO_PORTFOLIO

change_cash   start: no holdings, A = 10
  c1 P is not None   c2 A is finite   c3 A is not 0 and not too big
  c4 CASH is not held as another type   c5 no cash is held   c6 A >= 0
  c7 fewer than 50 holdings
  Run 1 start -> OK, a new CASH holding
  Run 2 negate c7: 50 holdings -> HOLDING_LIMIT
  Run 3 negate c6: A = -10 -> INSUFFICIENT_CASH
  Run 4 negate c5: 100 of cash held, A = 10. New constraints: c6' total
        >= 0, c7' total is not 0 -> OK, 110
  Run 5 negate c7': A = -100 -> OK, the holding is removed
  Run 6 negate c6': A = -101 -> INSUFFICIENT_CASH
  Run 7 negate c4: CASH is held as a stock -> ASSET_TYPE_CONFLICT
  Run 8 negate c3: A = 0 -> AMOUNT_INVALID
  Run 9 negate c2: A = None -> AMOUNT_INVALID
  Run 10 negate c1: P = None -> NO_PORTFOLIO

sell_holding   start: VUSA etf 10 held, Q = 4
  c1 lookup works   c2 Q is valid   c3 not cash   c4 not a bond fraction
  c5 held - Q >= 0   c6 held - Q is not 0
  Run 1 start -> OK, 6 left          Run 2 negate c6: Q = 10 -> OK, removed
  Run 3 negate c5: Q = 11 -> INSUFFICIENT_QUANTITY
  Run 4 negate c4: a bond, Q = 2.5 -> BOND_WHOLE_UNITS
  Run 5 negate c3: cash held -> USE_WITHDRAWAL
  Run 6 negate c2: Q = 0 -> QUANTITY_INVALID
  Run 7 negate c1: S = "AAPL" -> NOT_HELD

apply_transaction   start: a deposit of 10
  c1 P is not None   c2 T is a dict   c3 K is text   c4 K is known
  c5 K is not buy   c6 K is not sell   c7 K is not dividend
  c8 the amount is valid   c9 K is not withdrawal
  Run 1 start -> OK, 10 of cash
  Run 2 negate c9: K = withdrawal, 100 of cash -> OK, 70
  Run 3 negate c8: amount 0 -> AMOUNT_INVALID
  Run 4 negate c7: K = dividend on a held VUSA. New constraints: c7a the
        lookup works, c7b not cash, c8' the amount is valid, c9' K is not
        withdrawal -> OK, 5 of cash
  Run 5 negate c9' : no solution (K is a dividend, so it is not a
        withdrawal)
  Run 6 negate c8': amount 0 -> AMOUNT_INVALID
  Run 7 negate c7b: the symbol is cash -> DIVIDEND_ON_CASH
  Run 8 negate c7a: the symbol is not held -> NOT_HELD
  Run 9 negate c6: K = sell -> OK
  Run 10 negate c5: K = buy. New constraint c5a asset type is not cash
        -> OK
  Run 11 negate c5a: asset type is cash -> USE_DEPOSIT
  Run 12 negate c4: K = "gift" -> TYPE_INVALID
  Run 13 negate c3: K = 5 -> TYPE_INVALID
  Run 14 negate c2: T is not a dict -> TRANSACTION_INVALID
  Run 15 negate c1: P = None -> NO_PORTFOLIO

  (Run 5 has no solution, so it has no run in the table. The numbers in the
  table below skip it: 14 runs, and the same 14 paths as symbolic execution.)
  After the last run there are no constraints left to negate.
"""

import unittest

from pk359.test.whitebox.symbolic_execution.test_transactions import (
    BUY, outcome, trace)

# Run, setup, arguments after the portfolio, expected (code, quantity).
FINITE_RUNS = [
    (1, "-", (5,), True), (2, "-", (float("inf"),), False),
    (3, "-", (10 ** 400,), False), (4, "-", ("5",), False),
]
FIND_RUNS = [
    (1, "vusa", ("VUSA",), ("OK", 10)),
    (2, "vusa", ("AAPL",), ("NOT_HELD", None)),
    (3, "vusa", (5,), ("SYMBOL_NOT_TEXT", None)),
    (4, "none", ("VUSA",), ("NO_PORTFOLIO", None)),
]
CASH_RUNS = [
    (1, "empty", (10,), ("OK", 10)),
    (2, "fifty", (10,), ("HOLDING_LIMIT", None)),
    (3, "empty", (-10,), ("INSUFFICIENT_CASH", None)),
    (4, "cash", (10,), ("OK", 110)),
    (5, "cash", (-100,), ("OK", 0)),
    (6, "cash", (-101,), ("INSUFFICIENT_CASH", None)),
    (7, "cash_stock", (10,), ("ASSET_TYPE_CONFLICT", None)),
    (8, "empty", (0,), ("AMOUNT_INVALID", None)),
    (9, "empty", (None,), ("AMOUNT_INVALID", None)),
    (10, "none", (10,), ("NO_PORTFOLIO", None)),
]
SELL_RUNS = [
    (1, "vusa", ("VUSA", 4), ("OK", 6)),
    (2, "vusa", ("VUSA", 10), ("OK", 0)),
    (3, "vusa", ("VUSA", 11), ("INSUFFICIENT_QUANTITY", None)),
    (4, "bond", ("GILT", 2.5), ("BOND_WHOLE_UNITS", None)),
    (5, "cash", ("CASH", 4), ("USE_WITHDRAWAL", None)),
    (6, "vusa", ("VUSA", 0), ("QUANTITY_INVALID", None)),
    (7, "vusa", ("AAPL", 4), ("NOT_HELD", None)),
]
APPLY_RUNS = [
    (1, "empty", ({"type": "deposit", "amount": 10},), ("OK", 10)),
    (2, "cash", ({"type": "withdrawal", "amount": 30},), ("OK", 70)),
    (3, "empty", ({"type": "deposit", "amount": 0},),
     ("AMOUNT_INVALID", None)),
    (4, "vusa", ({"type": "dividend", "symbol": "VUSA", "amount": 5},),
     ("OK", 5)),
    (6, "vusa", ({"type": "dividend", "symbol": "VUSA", "amount": 0},),
     ("AMOUNT_INVALID", None)),
    (7, "cash", ({"type": "dividend", "symbol": "CASH", "amount": 5},),
     ("DIVIDEND_ON_CASH", None)),
    (8, "empty", ({"type": "dividend", "symbol": "VUSA", "amount": 5},),
     ("NOT_HELD", None)),
    (9, "vusa", ({"type": "sell", "symbol": "VUSA", "quantity": 4},),
     ("OK", 6)),
    (10, "empty", (BUY,), ("OK", 2)),
    (11, "empty", (dict(BUY, asset_type="cash"),), ("USE_DEPOSIT", None)),
    (12, "empty", ({"type": "gift"},), ("TYPE_INVALID", None)),
    (13, "empty", ({"type": 5},), ("TYPE_INVALID", None)),
    (14, "empty", ("deposit",), ("TRANSACTION_INVALID", None)),
    (15, "none", ({"type": "deposit", "amount": 10},),
     ("NO_PORTFOLIO", None)),
]
TABLES = {
    "is_finite_number": FINITE_RUNS, "find_holding": FIND_RUNS,
    "change_cash": CASH_RUNS, "sell_holding": SELL_RUNS,
    "apply_transaction": APPLY_RUNS,
}


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def test_every_run_gives_the_result_the_solver_expects(self):
        for name, table in TABLES.items():
            for number, setup, arguments, expected in table:
                with self.subTest(function=name, run=number):
                    result, _ = trace(name, setup, arguments)
                    self.assertEqual(expected, outcome(result))

    def test_every_run_reaches_a_path_that_no_earlier_run_reached(self):
        """A path is a series of lines and a result."""
        for name, table in TABLES.items():
            seen = set()
            for number, setup, arguments, _ in table:
                with self.subTest(function=name, run=number):
                    result, lines = trace(name, setup, arguments)
                    path = (lines, outcome(result))
                    self.assertNotIn(path, seen)
                    seen.add(path)

    def test_the_search_ends_with_the_paths_of_symbolic_execution(self):
        """4 + 4 + 10 + 7 + 14 = 39 runs, the same 39 paths. One negation
        (run 5 of apply_transaction) has no solution and has no run."""
        self.assertEqual(
            39, sum(len(table) for table in TABLES.values()))
        self.assertEqual(
            [1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
            [run[0] for run in APPLY_RUNS])


if __name__ == "__main__":
    unittest.main()
