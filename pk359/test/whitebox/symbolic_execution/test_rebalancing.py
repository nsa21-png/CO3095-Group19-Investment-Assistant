"""White-box tests: symbolic execution (user story #18).

Tool: unittest, with sys.settrace to show which lines each test runs. The
path tree below was made by hand: each decision splits a path, and the
path condition is the list of choices taken. One test input is solved for
each path. The tests check the result of every path, and the traces show
that the paths that are said to differ really run different lines.

suggest_rebalancing (P portfolio, T targets, G gap, S the smallest trade,
                     R the rows of the balance check, biggest gap first)
  the code of detect_imbalance is not OK
      yes: Path 1 (P is None, NO_PORTFOLIO), Path 2 (T not valid), Path 3
           (G not valid), Path 4 (no holdings, EMPTY_PORTFOLIO) and
           Path 5 (worth nothing, ZERO_VALUE): one line returns the code
  no: S is not a number, is below 0 or is above MAX_AMOUNT
      yes: Path 6 (not a number), Path 7 (below 0) and Path 8 (above the
           limit), MIN_TRADE_INVALID
      no: for each row of R, in turn, one of
            A  the row is on target, so it is skipped
            Z  the amount rounds to 0.00, so it is skipped
            S  the amount is below S, so it is skipped
            T  a trade (a sell when the amount is below 0, else a buy)
          The rows come biggest gap first and the amount follows the gap,
          so the rows that are skipped are the last ones: the possible
          rows are T...T then S or Z, then A...A.
          2 rows:   Path 9 (T, T)  Path 10 (S, S)  Path 11 (Z, Z)
                    Path 12 (A, A)
          1 row:    Path 13 (A)
          3 rows:   Path 14 (A, A, A)  Path 15 (T, T, A)
                    Path 16 (T, A, A) a sell  Path 17 (T, A, A) a buy
                    Path 18 (S, S, A)  Path 19 (T, T, T)  Path 20 (T, T, S)
          6 rows:   Path 21 (T, T, T, T, T, T)
  Paths 1 to 5 return from one line, and "not a number or below 0" is
  one line, so Paths 6 and 7 run the same lines. Path 8 goes on to the
  second line of the condition. Z and S are one line, so Paths 10 and 11
  run the same lines, and a sell and a buy run the same lines, so Paths
  16 and 17 do too. What tells the other traces apart is the number of
  rows and the order of A, S or Z, and T: 21 paths, 14 different traces.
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
TWO = [("A", "stock", 1, 100)]
THREE = [("A", "stock", 1, 100), ("B", "bond", 1, 100),
         ("C", "etf", 1, 100)]
SIX = [("S", "stock", 1, 100), ("E", "etf", 1, 100),
       ("F", "fund", 1, 100), ("B", "bond", 1, 100),
       ("C", "cash", 100, None), ("X", "crypto", 1, 100)]
NOTHING = ("OK", ())
# Path, rows, targets, gap, smallest trade, expected (code, trades).
PATHS = [
    (1, None, ON, 0, 0, ("NO_PORTFOLIO", None)),
    (2, MAIN, {}, 0, 0, ("TARGETS_INVALID", None)),
    (3, MAIN, ON, "5", 0, ("TOLERANCE_INVALID", None)),
    (4, [], ON, 0, 0, ("EMPTY_PORTFOLIO", None)),
    (5, [("A", "stock", 0, 10)], ON, 0, 0, ("ZERO_VALUE", None)),
    (6, MAIN, ON, 0, "x", ("MIN_TRADE_INVALID", None)),
    (7, MAIN, ON, 0, -1, ("MIN_TRADE_INVALID", None)),
    (8, MAIN, ON, 0, MAX_AMOUNT + 1, ("MIN_TRADE_INVALID", None)),
    (9, TWO, {"stock": 50, "cash": 50}, 0, 0,
     ("OK", (("sell", "stock", 50.0), ("buy", "cash", 50.0)))),
    (10, TWO, {"stock": 50, "cash": 50}, 0, 60, NOTHING),
    (11, [("A", "stock", 1, 0.5)], {"stock": 99.99, "cash": 0.01}, 0, 0,
     NOTHING),
    (12, TWO, {"stock": 50, "cash": 50}, 50, 0, NOTHING),
    (13, TWO, {"stock": 100}, 0, 0, NOTHING),
    (14, MAIN, {"stock": 60, "bond": 30, "cash": 10}, 0, 0, NOTHING),
    (15, MAIN, ON, 0, 0,
     ("OK", (("sell", "stock", 100.0), ("buy", "cash", 100.0)))),
    (16, MAIN, {"stock": 54, "bond": 33, "cash": 13}, 5, 0,
     ("OK", (("sell", "stock", 60.0),))),
    (17, MAIN, {"stock": 57, "bond": 28, "cash": 15}, 3, 0,
     ("OK", (("buy", "cash", 50.0),))),
    (18, MAIN, ON, 0, 150, NOTHING),
    (19, THREE, {"stock": 20, "bond": 40, "etf": 40}, 0, 0,
     ("OK", (("sell", "stock", 40.0), ("buy", "bond", 20.0),
             ("buy", "etf", 20.0)))),
    (20, MAIN, {"stock": 50, "bond": 27, "cash": 23}, 0, 50,
     ("OK", (("sell", "stock", 100.0), ("buy", "cash", 130.0)))),
    (21, SIX, {"stock": 30, "etf": 10, "fund": 20, "bond": 15, "cash": 5,
               "crypto": 20}, 0, 0,
     ("OK", (("sell", "cash", 70.0), ("sell", "etf", 40.0),
             ("sell", "bond", 10.0), ("buy", "stock", 80.0),
             ("buy", "crypto", 20.0), ("buy", "fund", 20.0)))),
]


class TestSymbolicExecution(unittest.TestCase):
    """One case for each path in the symbolic tree."""

    def test_every_path_gives_the_expected_result(self):
        for path, rows, targets, gap, smallest, expected in PATHS:
            with self.subTest(path=path):
                result, _ = run_rebalancing(rows, targets, gap, smallest)
                self.assertEqual(expected, outcome(result))

    def test_suggest_rebalancing_has_21_paths_and_14_traces(self):
        traces = {run_rebalancing(rows, targets, gap, smallest)[1]
                  for _, rows, targets, gap, smallest, _ in PATHS}
        self.assertEqual((21, 14), (len(PATHS), len(traces)))

    def test_paths_that_share_a_trace_are_the_ones_the_tree_names(self):
        by_trace = {}
        for path, rows, targets, gap, smallest, _ in PATHS:
            by_trace.setdefault(
                run_rebalancing(rows, targets, gap, smallest)[1],
                []).append(path)
        shared = sorted(group for group in by_trace.values()
                        if len(group) > 1)
        self.assertEqual([[1, 2, 3, 4, 5], [6, 7], [10, 11], [16, 17]],
                         shared)

    def test_a_longer_run_repeats_the_lines_of_the_loop(self):
        rows_run = {}
        for path, rows, targets, gap, smallest, _ in PATHS:
            if path in (13, 12, 9, 21):
                rows_run[path] = len(
                    run_rebalancing(rows, targets, gap, smallest)[1])
        self.assertLess(rows_run[13], rows_run[12])
        self.assertLess(rows_run[12], rows_run[9])
        self.assertLess(rows_run[9], rows_run[21])


if __name__ == "__main__":
    unittest.main()
