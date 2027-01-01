"""White-box tests: concolic testing (user story #18).

Tool: unittest, with constraints negated and solved by hand. The function
is run with real inputs while its path condition is recorded. One
constraint is then negated, with the constraints before it kept and the
ones after it dropped, and solved to give an input for a new path. The
search stops when every constraint of every run has been negated or has no
solution. The tests run every input, compare the result with the one the
solver expects, and trace each run with sys.settrace to show that every run
reaches a path that no earlier run reached.

The runs are numbered in the order they were found. Run 1 is the starting
input. Each later run negates one constraint of an earlier run, starting
with the last constraint (the deepest decision first). A negation that has
no solution, or whose solution repeats a path that was already found, gives
no run, and the numbers continue without a gap. A loop runs again and
again with the same decisions, so the search stops after the rounds that
are shown (four rows).

suggest_rebalancing   start: 600 stock, 300 bond and 100 cash, the
  targets 50, 30 and 20, a gap of 0 and a smallest trade of 0
  c1 the code of detect_imbalance is OK
  c2 S (the smallest trade) is a finite number   c3 S >= 0
  c4 S <= MAX_AMOUNT
  row 1 (cash, the biggest gap)
    c5 it is off target   c6 its amount is not 0   c7 its amount >= S
  row 2 (stock)
    c8 it is off target   c9 its amount is not 0   c10 its amount >= S
  row 3 (bond)
    c11 it is on target (skipped)
  c12 there is no 4th row
  Run 1 start -> sell stock 100, buy cash 100 (rows T, T, A)
  Run 2 negate c12: a 4th type (etf 10, cash 10) -> a 4th row (T, T, A, A)
  Run 3 negate c11: bond 35 and cash 15 -> all three rows traded (T, T, T)
  Run 4 negate c10: targets 50, 27 and 23, S = 110 -> the 2nd row (the
        stock sale of 100) is below S (T, S, S)
  Run 5 negate c9: 21 bond, 7 etf, 12 stock and targets 52.48, 17.51 and
        30.01 -> the 2nd row is off target but its amount rounds to 0.00
        (T, Z, Z)
  Run 6 negate c8: a gap of 5 and targets 54, 33 and 13 -> the 2nd row is
        on target (T, A, A)
  Run 7 negate c7: S = 150 -> the 1st row is below S (S, S, A)
  Run 8 negate c6: 0.5 of stock and targets 99.99 and 0.01 -> the 1st
        amount rounds to 0.00 (Z, Z)
  Run 9 negate c5: every type on target (A, A, A)
  Run 10 negate c4: S = MAX_AMOUNT + 1 -> MIN_TRADE_INVALID
  Run 11 negate c3: S = -1 -> MIN_TRADE_INVALID, stopping on the first
        line of the condition (Run 10 goes on to the second line)
  Run 12 negate c1: no portfolio -> NO_PORTFOLIO
  Negating c2 (S = "x") runs the same lines as Run 11 and gives the same
  result, so it is not a new path. The runs are numbered 1 to 12 in the
  order that they were found.
"""

import copy
import sys
import unittest

from investment_assistant import portfolio as portfolio_module
from investment_assistant.portfolio import MAX_AMOUNT, Holding, Portfolio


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


def portfolio_of(rows):
    """Return the portfolio that the rows (symbol, type, quantity, price)
    describe, or None for None."""
    if rows is None:
        return None
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol, asset_type, quantity, price in rows:
        portfolio.holdings[symbol] = Holding(
            symbol, asset_type, quantity, 1.0)
        if price is not None:
            portfolio.prices[symbol] = price
    return portfolio


def run_rebalancing(rows, targets, gap, smallest):
    """Run suggest_rebalancing on a new portfolio."""
    return trace(portfolio_module.suggest_rebalancing,
                 (portfolio_of(rows), targets, gap, smallest))


def outcome(result):
    """Reduce a result to (code, ((action, type, amount), ...))."""
    code, report = result
    if report is None:
        return (code, None)
    return (code, tuple((t["action"], t["asset_type"], t["amount"])
                        for t in report["trades"]))


MAIN = [("A", "stock", 6, 100), ("B", "bond", 3, 100),
        ("C", "cash", 100, None)]
ON = {"stock": 50, "bond": 30, "cash": 20}
NOTHING = ("OK", ())
# Run, rows, targets, gap, smallest trade, expected (code, trades).
RUNS = [
    (1, MAIN, ON, 0, 0,
     ("OK", (("sell", "stock", 100.0), ("buy", "cash", 100.0)))),
    (2, MAIN, {"stock": 50, "bond": 30, "cash": 10, "etf": 10}, 0, 0,
     ("OK", (("sell", "stock", 100.0), ("buy", "etf", 100.0)))),
    (3, MAIN, {"stock": 50, "bond": 35, "cash": 15}, 0, 0,
     ("OK", (("sell", "stock", 100.0), ("buy", "bond", 50.0),
             ("buy", "cash", 50.0)))),
    (4, MAIN, {"stock": 50, "bond": 27, "cash": 23}, 0, 110,
     ("OK", (("buy", "cash", 130.0),))),
    (5, [("A", "bond", 1, 21.0), ("B", "etf", 1, 7.0),
         ("C", "stock", 1, 12.0)],
     {"bond": 52.48, "etf": 17.51, "stock": 30.01}, 0, 0,
     ("OK", (("sell", "bond", 0.01),))),
    (6, MAIN, {"stock": 54, "bond": 33, "cash": 13}, 5, 0,
     ("OK", (("sell", "stock", 60.0),))),
    (7, MAIN, ON, 0, 150, NOTHING),
    (8, [("A", "stock", 1, 0.5)], {"stock": 99.99, "cash": 0.01}, 0, 0,
     NOTHING),
    (9, MAIN, {"stock": 60, "bond": 30, "cash": 10}, 0, 0, NOTHING),
    (10, MAIN, ON, 0, MAX_AMOUNT + 1, ("MIN_TRADE_INVALID", None)),
    (11, MAIN, ON, 0, -1, ("MIN_TRADE_INVALID", None)),
    (12, None, ON, 0, 0, ("NO_PORTFOLIO", None)),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def runs(self):
        """Yield (run, outcome, lines, expected) for every run."""
        for run, rows, targets, gap, smallest, expected in RUNS:
            result, lines = run_rebalancing(rows, targets, gap, smallest)
            yield run, outcome(result), lines, expected

    def test_every_run_gives_the_result_the_solver_expects(self):
        for run, got, _, expected in self.runs():
            with self.subTest(run=run):
                self.assertEqual(expected, got)

    def test_every_run_reaches_a_path_that_no_earlier_run_reached(self):
        """A path is a series of lines and a result."""
        seen = set()
        for run, got, lines, _ in self.runs():
            with self.subTest(run=run):
                path = (lines, str(got))
                self.assertNotIn(path, seen)
                seen.add(path)

    def test_the_search_ends_when_no_constraint_is_left_to_negate(self):
        """12 runs."""
        self.assertEqual(12, len(RUNS))
        self.assertEqual(list(range(1, 13)), [run[0] for run in RUNS])


if __name__ == "__main__":
    unittest.main()
