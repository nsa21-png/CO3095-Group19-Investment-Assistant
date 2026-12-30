"""White-box tests: concolic testing (user story #15).

Tool: unittest, with constraints negated and solved by hand. Each function
is run with real inputs while its path condition is recorded. One
constraint is then negated and solved to give an input for a new path. The
tests run every input, compare the result with the one the solver expects,
and trace each run with sys.settrace to show that every run reaches a path
that no earlier run reached (a path is a series of lines plus a result).

Runs are numbered in the order they were found. Run 1 is the starting
input. Constraints are negated from the deepest decision to the first. A
run found by negating constraint k only negates the constraints after k
(the constraints before k are the same as in its parent). Loops are
explored to two passes.

value_holding   start: a stock, 4 units, average cost 10, price 15
  c1 the asset is not cash
  c2 the price is usable (finite, above 0, and 4 x price is finite).
     It is one decision on two lines, with three parts. A solver picks one
     part to break. Run 4 breaks the first. The other parts are checked by
     the condition tests.
  c3 the cost is above 0
  Run 1 start -> price 15, priced, 50 %
  Run 2 negate c3: the average cost is 0 -> no percentage
  Run 3 negate c2: the price is None -> valued at cost, priced False
  Run 4 negate c3 of run 3: price None and cost 0 -> no percentage
  Run 5 negate c1: the asset is cash -> price 1, priced
  Run 6 negate c3 of run 5: cash with a cost of 0 -> no percentage

portfolio_performance   start: VUSA, 10 units at 10, price 12
  c1 P is not None        c2 the holdings are not empty
  Row 1:
  c3 the total value is above 0    c4 the row is priced
  c5 the asset is not cash         c6 the row has a percentage
  c7 there is no best yet          c8 there is no worst yet
  c9 there is no other row         c10 the total cost is above 0
  c11 there is a best row          c12 there is a worst row
  Run 1 start -> OK, best VUSA, worst VUSA
  c12 and c11 cannot be negated: the first row that can be best also
  sets the worst, so best and worst exist together, and row 1 sets both.
  Run 2 negate c10: the total cost is 0, so the cost of row 1 is 0 and c6
        becomes false too -> OK, no best, no worst, no percentage
  Run 3 negate c9: a second row (new constraints c4' c5' c6' priced, a
        stock with a percentage; c13 it beats the best; c14 it is below
        the worst). The solver picks a row that does not beat the best
        and is below the worst -> worst is the second row
  Run 4 negate c14: the second row has the same percentage as the worst
        -> best and worst stay on row 1
  Run 5 negate c13: the second row beats the best -> best is row 2
  (c8 and c7 of row 1 cannot be negated: best and worst are None before
  the first row, so there is no solution. Constraints c4' to c6' repeat
  c4 to c6 and are not negated again.)
  Negate c6: the row has no percentage, but c10 needs a total cost above
        0, which a row of cost 0 cannot give. There is no solution.
  Negate c5: the asset is cash. The row runs the same lines and gives the
        same result as run 2, so the search drops it (not a new path).
  Run 6 negate c4: the row has no price -> OK, in "unpriced"
  Run 7 negate c3: the price is so small that the total value is 0
        -> OK, weight 0
  Run 8 negate c2: no holdings -> EMPTY_PORTFOLIO
  Run 9 negate c1: P is None -> NO_PORTFOLIO
  (The cash row of the negation of c5 is checked in the symbolic tests.)
"""

import unittest

from pk359.test.whitebox.symbolic_execution.test_performance import (
    make, performance_outcome, run_performance, run_value, value_outcome)

# Run, (type, quantity, cost, price), expected (price, priced, value, pct).
VALUE_RUNS = [
    (1, ("stock", 4, 10.0, 15.0), (15.0, True, 60.0, 50.0)),
    (2, ("stock", 4, 0.0, 15.0), (15.0, True, 60.0, None)),
    (3, ("stock", 4, 10.0, None), (10.0, False, 40.0, 0.0)),
    (4, ("stock", 4, 0.0, None), (0.0, False, 0.0, None)),
    (5, ("cash", 4, 1.0, 15.0), (1.0, True, 4.0, 0.0)),
    (6, ("cash", 4, 0.0, 15.0), (1.0, True, 4.0, None)),
]
# Run, portfolio, expected (code, best, worst, unpriced, weights).
PERFORMANCE_RUNS = [
    (1, make(("VUSA", "etf", 10, 10.0), VUSA=12.0),
     ("OK", "VUSA", "VUSA", (), (100.0,))),
    (2, make(("VUSA", "etf", 10, 0.0), VUSA=12.0),
     ("OK", None, None, (), (100.0,))),
    (3, make(("VUSA", "etf", 10, 10.0), ("A", "stock", 1, 10.0),
             VUSA=12.0, A=11.0),
     ("OK", "VUSA", "A", (), (91.6, 8.4))),
    (4, make(("VUSA", "etf", 10, 10.0), ("A", "stock", 1, 10.0),
             VUSA=12.0, A=12.0),
     ("OK", "VUSA", "VUSA", (), (90.91, 9.09))),
    (5, make(("VUSA", "etf", 10, 10.0), ("A", "stock", 1, 1.0),
             VUSA=12.0, A=2.0),
     ("OK", "A", "VUSA", (), (98.36, 1.64))),
    (6, make(("VUSA", "etf", 10, 10.0)),
     ("OK", None, None, ("VUSA",), (100.0,))),
    (7, make(("VUSA", "etf", 10, 10.0), VUSA=5e-324),
     ("OK", "VUSA", "VUSA", (), (0.0,))),
    (8, make(), ("EMPTY_PORTFOLIO", None, None, None, None)),
    (9, None, ("NO_PORTFOLIO", None, None, None, None)),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def runs(self):
        """Yield (function, run, outcome, lines, expected) for every run."""
        for run, case, expected in VALUE_RUNS:
            result, lines = run_value(case)
            yield "value_holding", run, value_outcome(result), lines, expected
        for run, portfolio, expected in PERFORMANCE_RUNS:
            result, lines = run_performance(portfolio)
            yield ("portfolio_performance", run,
                   performance_outcome(result), lines, expected)

    def test_every_run_gives_the_result_the_solver_expects(self):
        for name, run, outcome, _, expected in self.runs():
            with self.subTest(function=name, run=run):
                self.assertEqual(expected, outcome)

    def test_every_run_reaches_a_path_that_no_earlier_run_reached(self):
        """A path is a series of lines and a result."""
        seen = {}
        for name, run, outcome, lines, _ in self.runs():
            with self.subTest(function=name, run=run):
                path = (lines, outcome)
                self.assertNotIn(path, seen.setdefault(name, set()))
                seen[name].add(path)

    def test_the_search_ends_when_no_constraint_is_left_to_negate(self):
        """6 + 9 = 15 runs."""
        self.assertEqual(
            (6, 9), (len(VALUE_RUNS), len(PERFORMANCE_RUNS)))


if __name__ == "__main__":
    unittest.main()
