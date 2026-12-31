"""White-box tests: symbolic execution (user story #15).

Tool: unittest, with path conditions worked out by hand. Each function is
run with symbols for its inputs. Every decision splits the path in two (yes
branch first), and the path condition of each leaf is solved to give a real
input. The test then runs every solution and traces it with sys.settrace,
to show that the number of different series of lines is what the tree
predicts. Two kinds of decision make no new line: the parts of one
compound decision, and the "x if cond else y" decisions (they are inside
one line). Paths that differ only by those have the same trace, and the
tree says so.

value_holding (H holding, p price, C the cost, n the quantity)
  H is cash
  |-- yes: C > 0
  |   |-- yes: Path 1 (price 1, priced)
  |   `-- no: Path 2 (price 1, no percentage)
  `-- no: p is not usable. That decision has three parts: p is not finite,
      p is 0 or less, n x p is not finite. Any one makes p unusable
      |-- yes (3 ways: Paths 3, 4, 5): C > 0
      |   |-- yes: Paths 3, 4, 5 (valued at cost)
      |   `-- no: Paths 6, 7, 8 (valued at cost, no percentage)
      `-- no: C > 0
          |-- yes: Path 9 (n x p, a percentage)
          `-- no: Path 10 (n x p, no percentage)
  10 paths. C > 0 is decided in the return line, so it adds no new line.
  The decision "p is not usable" is on two lines: the first two parts
  (not finite, 0 or less) are on the first, and the last part (the value
  overflows) is on the second. So there are 4 different traces: cash,
  unusable by one of the first two parts (Paths 3, 4, 6, 7), unusable by
  the overflow (Paths 5, 8) and usable (Paths 9, 10).

portfolio_performance (P, holdings in the order of the rows)
  P is None                                      Path 1 NO_PORTFOLIO
  the holdings are empty                         Path 2 EMPTY_PORTFOLIO
  rows are made. For each row, in order:
    the row is not priced
    |-- yes: the symbol goes in "unpriced"
    `-- no: the asset is not cash and the row has a percentage
        |-- no: nothing (cash, or the cost is 0)
        `-- yes: best is None or the row beats the best
            |-- yes: best = row     (always true for the first such row)
            `-- no: nothing
            and worst is None or the row is below the worst
            |-- yes: worst = row
            `-- no: nothing
  The tree is followed for 1 row, and for 2 rows where the second row can
  change what the first one set. The leaves, solved to real inputs:
  Path 3  1 row, not priced
  Path 4  1 row, cash
  Path 5  1 row, a stock with a cost of 0 (no percentage)
  Path 6  1 row, a stock with a percentage: best and worst set
  Path 7  as Path 6 with a total value of 0 (weight 0). The weight and
          the total cost are decided in "x if cond else y" lines, so this
          has the same trace as Path 6
  Path 8  2 rows: the second beats the best, and is not below the worst
  Path 9  2 rows: the second is below the worst, and does not beat the best
  Path 10 2 rows: the second has the same percentage (neither changes)
  Path 11 2 rows: the first is not priced, the second sets best and worst
  Path 12 2 rows: the first is cash, the second sets best and worst
  Paths 4 and 5 have the same trace (both fail the second part of the
  "elif" test) and so do Paths 6 and 7. 12 paths, 10 different traces.
"""

import copy
import sys
import unittest

from investment_assistant import portfolio as portfolio_module
from investment_assistant.portfolio import Holding, Portfolio


def make(*holdings, **prices):
    """Return a portfolio of (symbol, type, quantity, cost) tuples."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol, kind, quantity, cost in holdings:
        portfolio.holdings[symbol] = Holding(symbol, kind, quantity, cost)
    portfolio.prices.update(prices)
    return portfolio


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


def run_value(case):
    """Run value_holding on (type, quantity, cost, price)."""
    kind, quantity, cost, price = case
    return trace(portfolio_module.value_holding,
                 (Holding("X", kind, quantity, cost), price))


def run_performance(portfolio):
    """Run portfolio_performance on a portfolio."""
    return trace(portfolio_module.portfolio_performance, (portfolio,))


def value_outcome(row):
    """Reduce a row to (price, priced, value, gain_percent)."""
    return (row["price"], row["priced"], row["value"], row["gain_percent"])


def performance_outcome(result):
    """Reduce a result to (code, best, worst, unpriced, weights)."""
    code, report = result
    if report is None:
        return code, None, None, None, None
    return (code, report["best"], report["worst"],
            tuple(report["unpriced"]),
            tuple(row["weight"] for row in report["rows"]))


# Path, (type, quantity, cost, price), expected (price, priced, value, pct).
VALUE_PATHS = [
    (1, ("cash", 4, 1.0, 9), (1.0, True, 4.0, 0.0)),
    (2, ("cash", 4, 0.0, 9), (1.0, True, 4.0, None)),
    (3, ("stock", 4, 10.0, float("inf")), (10.0, False, 40.0, 0.0)),
    (4, ("stock", 4, 10.0, 0), (10.0, False, 40.0, 0.0)),
    (5, ("stock", 4, 10.0, 1e308), (10.0, False, 40.0, 0.0)),
    (6, ("stock", 4, 0.0, float("nan")), (0.0, False, 0.0, None)),
    (7, ("stock", 4, 0.0, -2), (0.0, False, 0.0, None)),
    (8, ("stock", 4, 0.0, 1e308), (0.0, False, 0.0, None)),
    (9, ("stock", 4, 10.0, 15.0), (15.0, True, 60.0, 50.0)),
    (10, ("stock", 4, 0.0, 15.0), (15.0, True, 60.0, None)),
]
UP = ("A", "stock", 1, 10.0)
# Path, portfolio, expected (code, best, worst, unpriced, weights).
PERFORMANCE_PATHS = [
    (1, None, ("NO_PORTFOLIO", None, None, None, None)),
    (2, make(), ("EMPTY_PORTFOLIO", None, None, None, None)),
    (3, make(UP), ("OK", None, None, ("A",), (100.0,))),
    (4, make(("CASH", "cash", 5, 1.0)),
     ("OK", None, None, (), (100.0,))),
    (5, make(("A", "stock", 1, 0.0), A=3.0),
     ("OK", None, None, (), (100.0,))),
    (6, make(UP, A=12.0), ("OK", "A", "A", (), (100.0,))),
    (7, make(UP, A=5e-324), ("OK", "A", "A", (), (0.0,))),
    (8, make(("A", "stock", 1, 30.0), ("B", "stock", 1, 10.0),
             A=30.0, B=20.0), ("OK", "B", "A", (), (60.0, 40.0))),
    (9, make(("A", "stock", 1, 10.0), ("B", "stock", 1, 10.0),
             A=30.0, B=20.0), ("OK", "A", "B", (), (60.0, 40.0))),
    (10, make(("A", "stock", 1, 10.0), ("B", "stock", 1, 10.0),
              A=12.0, B=12.0), ("OK", "A", "A", (), (50.0, 50.0))),
    (11, make(("A", "stock", 1, 10.0), ("B", "stock", 1, 5.0), B=9.0),
     ("OK", "B", "B", ("A",), (52.63, 47.37))),
    (12, make(("CASH", "cash", 20, 1.0), ("B", "stock", 1, 5.0), B=9.0),
     ("OK", "B", "B", (), (68.97, 31.03))),
]


class TestSymbolicExecution(unittest.TestCase):
    """One case for each path in the symbolic trees."""

    def test_every_value_holding_path_gives_the_expected_result(self):
        for path, case, expected in VALUE_PATHS:
            with self.subTest(path=path):
                result, _ = run_value(case)
                self.assertEqual(expected, value_outcome(result))

    def test_every_portfolio_performance_path_gives_the_expected_result(self):
        for path, portfolio, expected in PERFORMANCE_PATHS:
            with self.subTest(path=path):
                result, _ = run_performance(portfolio)
                self.assertEqual(expected, performance_outcome(result))

    def test_value_holding_has_10_paths_and_4_traces(self):
        traces = {run_value(case)[1] for _, case, _ in VALUE_PATHS}
        self.assertEqual(10, len(VALUE_PATHS))
        self.assertEqual(4, len(traces))

    def test_portfolio_performance_has_12_paths_and_10_traces(self):
        traces = {run_performance(p)[1] for _, p, _ in PERFORMANCE_PATHS}
        self.assertEqual(12, len(PERFORMANCE_PATHS))
        self.assertEqual(10, len(traces))

    def test_paths_that_share_a_trace_are_the_ones_the_tree_names(self):
        by_trace = {}
        for path, portfolio, _ in PERFORMANCE_PATHS:
            by_trace.setdefault(run_performance(portfolio)[1], []).append(
                path)
        self.assertEqual(
            [[4, 5], [6, 7]],
            sorted(group for group in by_trace.values() if len(group) > 1))


if __name__ == "__main__":
    unittest.main()
