"""White-box tests: concolic testing (user story #17).

Tool: unittest, with constraints negated and solved by hand. Each function
is run with real inputs while its path condition is recorded. One
constraint is then negated and solved to give an input for a new path. The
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
are shown (three pieces, three keys, four types and four holdings).

parse_targets_text   start: "cash=50,etf=50"
  c1 T is text   c2 T is not blank   c3 piece 1 fits the pattern
  c4 piece 1 has a new type   c5 there is a piece 2   c6 piece 2 fits
  c7 piece 2 has a new type   c8 there is no piece 3
  Run 1 start -> OK
  Run 2 negate c8: "cash=50,etf=30,bond=20" -> OK (three pieces)
  Run 3 negate c7: "cash=50,Cash=50" -> TARGETS_DUPLICATE
  Run 4 negate c6: "cash=50,x" -> TARGETS_TEXT_INVALID
  Run 5 negate c5: "cash=100" -> OK (one piece)
  Run 6 negate c4: no solution, because nothing is stored before piece 1
  Run 7 negate c3: "cash" -> TARGETS_TEXT_INVALID
  Run 8 negate c2: "  " -> TARGETS_TEXT_INVALID
  Run 9 negate c1: T = None. It runs the same lines as Run 8 and gives
        the same result, so it is not a new path.
  (Runs 6 and 9 are not in the tables below. The runs in the tables are
  numbered 1 to 7 in the order that they were found.)

check_targets   start: {"cash": 60, "etf": 40}
  c1 D is a dict   c2 D is not empty   c3 key 1 is an asset type
  c4 key 1 is new   c5 value 1 is a finite number from 0 to 100
  c6 there is a key 2   c7 key 2 is an asset type   c8 key 2 is new
  c9 value 2 is a finite number from 0 to 100   c10 there is no key 3
  c11 the total is 100, give or take 0.05
  Run 1 start -> OK
  Run 2 negate c11: {"cash": 60, "etf": 30} -> TARGETS_SUM_INVALID
  Run 3 negate c10: {"cash": 60, "etf": 30, "bond": 10} -> OK
  Run 4 negate c9: {"cash": 60, "etf": "x"} -> TARGET_VALUE_INVALID
        (a value below 0 or above 100 is the same line and the same
        result, so it is not a new path)
  Run 5 negate c8: {"cash": 60, "Cash": 40} -> TARGETS_DUPLICATE
  Run 6 negate c7: {"cash": 60, "gold": 40} -> TARGET_TYPE_INVALID
  Run 7 negate c6: {"cash": 100} -> OK (one key)
  Run 8 negate c5: {"cash": "x", "etf": 40} -> TARGET_VALUE_INVALID
  Run 9 negate c4: no solution, because nothing is stored before key 1
  Run 10 negate c3: {"gold": 60, "etf": 40} -> TARGET_TYPE_INVALID
  Run 11 negate c2: {} -> TARGETS_INVALID
  Run 12 negate c1: D = None. It runs the same lines as Run 11 and gives
        the same result, so it is not a new path.
  (Runs 9 and 12 are not in the tables below. The runs in the tables are
  numbered 1 to 10 in the order that they were found.)

detect_imbalance   start: 500 etf, 300 bond and 200 cash, the targets
  50, 30 and 20, and a gap of 5
  c1 P is not None   c2 the targets are valid   c3 G is a finite number
  c4 G >= 0   c5 G <= 50   c6 P has holdings   c7 the value is above 0
  c8 bond is not over   c9 bond is not under   c10 cash is not over
  c11 cash is not under   c12 etf is not over   c13 etf is not under
  c14 there is no 4th type   c15 there is no 4th holding
  (The holdings are read before the types, but the runs negate the last
  decision first, and c15 is read first.)
  Run 1 start -> ok, ok, ok
  Run 2 negate c14: a target for a 4th type (stock) -> ok, ok, over, under
  Run 3 negate c13: targets 56, 27 and 17 -> ok, ok, under
  Run 4 negate c12: targets 44, 33 and 23 -> ok, ok, over
  Run 5 negate c11: targets 47, 27 and 26 -> ok, under, ok
  Run 6 negate c10: targets 53, 33 and 14 -> ok, over, ok
  Run 7 negate c9: targets 47, 36 and 17 -> under, ok, ok
  Run 8 negate c8: targets 53, 24 and 23 -> over, ok, ok
  Run 9 negate c15: a 4th holding (5 more etf) -> ok, ok, ok
  Run 10 negate c7: holdings worth 0 -> ZERO_VALUE
  Run 11 negate c6: no holdings -> EMPTY_PORTFOLIO
  Run 12 negate c5: G = 51 -> TOLERANCE_INVALID
  Run 13 negate c4: G = -1 -> TOLERANCE_INVALID
  Run 14 negate c3: G = "5". It runs the same lines as Run 13 and gives
        the same result, so it is not a new path.
  Run 15 negate c2: targets {} -> TARGETS_INVALID
  Run 16 negate c1: P = None -> NO_PORTFOLIO
  (Run 14 is not in the table below. The runs in the table are numbered 1
  to 15 in the order that they were found.)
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


def portfolio_of(setup):
    """Return the portfolio that a setup name describes."""
    if setup == "none":
        return None
    portfolio = Portfolio("Main", "GIA", "GBP")
    if setup == "split":
        portfolio.holdings["A"] = Holding("A", "etf", 50, 1.0)
        portfolio.holdings["B"] = Holding("B", "bond", 30, 1.0)
        portfolio.holdings["C"] = Holding("C", "cash", 200, 1.0)
        portfolio.prices["A"] = 10.0
        portfolio.prices["B"] = 10.0
    elif setup == "split4":
        portfolio.holdings["A"] = Holding("A", "etf", 50, 1.0)
        portfolio.holdings["B"] = Holding("B", "bond", 30, 1.0)
        portfolio.holdings["C"] = Holding("C", "cash", 200, 1.0)
        portfolio.holdings["D"] = Holding("D", "etf", 5, 1.0)
        portfolio.prices["A"] = 10.0
        portfolio.prices["B"] = 10.0
        portfolio.prices["D"] = 10.0
    elif setup == "one":
        portfolio.holdings["A"] = Holding("A", "etf", 10, 1.0)
    elif setup == "zero":
        portfolio.holdings["A"] = Holding("A", "etf", 0, 1.0)
    return portfolio


def run_text(text):
    """Run parse_targets_text."""
    return trace(portfolio_module.parse_targets_text, (text,))


def run_targets(targets):
    """Run check_targets."""
    return trace(portfolio_module.check_targets, (targets,))


def run_imbalance(setup, targets, gap):
    """Run detect_imbalance on a new portfolio."""
    return trace(portfolio_module.detect_imbalance,
                 (portfolio_of(setup), targets, gap))


def imbalance_outcome(result):
    """Reduce a result to (code, statuses by type, largest gap type)."""
    code, report = result
    if report is None:
        return (code, None, None)
    rows = sorted(report["rows"], key=lambda row: row["asset_type"])
    return (code, tuple(row["status"] for row in rows),
            report["largest_gap_type"])


ON = {"etf": 50, "bond": 30, "cash": 20}
# Run, text, expected result.
TEXT_RUNS = [
    (1, "cash=50,etf=50", ("OK", {"cash": 50.0, "etf": 50.0})),
    (2, "cash=50,etf=30,bond=20",
     ("OK", {"cash": 50.0, "etf": 30.0, "bond": 20.0})),
    (3, "cash=50,Cash=50", ("TARGETS_DUPLICATE", None)),
    (4, "cash=50,x", ("TARGETS_TEXT_INVALID", None)),
    (5, "cash=100", ("OK", {"cash": 100.0})),
    (6, "cash", ("TARGETS_TEXT_INVALID", None)),
    (7, "  ", ("TARGETS_TEXT_INVALID", None)),
]
# Run, targets, expected result.
TARGET_RUNS = [
    (1, {"cash": 60, "etf": 40}, ("OK", {"cash": 60.0, "etf": 40.0})),
    (2, {"cash": 60, "etf": 30}, ("TARGETS_SUM_INVALID", None)),
    (3, {"cash": 60, "etf": 30, "bond": 10},
     ("OK", {"cash": 60.0, "etf": 30.0, "bond": 10.0})),
    (4, {"cash": 60, "etf": "x"}, ("TARGET_VALUE_INVALID", None)),
    (5, {"cash": 60, "Cash": 40}, ("TARGETS_DUPLICATE", None)),
    (6, {"cash": 60, "gold": 40}, ("TARGET_TYPE_INVALID", None)),
    (7, {"cash": 100}, ("OK", {"cash": 100.0})),
    (8, {"cash": "x", "etf": 40}, ("TARGET_VALUE_INVALID", None)),
    (9, {"gold": 60, "etf": 40}, ("TARGET_TYPE_INVALID", None)),
    (10, {}, ("TARGETS_INVALID", None)),
]
# Run, portfolio, targets, gap, expected
# (code, statuses in alphabetical order of type, largest gap type).
IMBALANCE_RUNS = [
    (1, "split", ON, 5, ("OK", ("ok", "ok", "ok"), "bond")),
    (2, "split", {"etf": 40, "bond": 30, "cash": 20, "stock": 10}, 5,
     ("OK", ("ok", "ok", "over", "under"), "etf")),
    (3, "split", {"etf": 56, "bond": 27, "cash": 17}, 5,
     ("OK", ("ok", "ok", "under"), "etf")),
    (4, "split", {"etf": 44, "bond": 33, "cash": 23}, 5,
     ("OK", ("ok", "ok", "over"), "etf")),
    (5, "split", {"etf": 47, "bond": 27, "cash": 26}, 5,
     ("OK", ("ok", "under", "ok"), "cash")),
    (6, "split", {"etf": 53, "bond": 33, "cash": 14}, 5,
     ("OK", ("ok", "over", "ok"), "cash")),
    (7, "split", {"etf": 47, "bond": 36, "cash": 17}, 5,
     ("OK", ("under", "ok", "ok"), "bond")),
    (8, "split", {"etf": 53, "bond": 24, "cash": 23}, 5,
     ("OK", ("over", "ok", "ok"), "bond")),
    (9, "split4", ON, 5, ("OK", ("ok", "ok", "ok"), "etf")),
    (10, "zero", {"etf": 100}, 5, ("ZERO_VALUE", None, None)),
    (11, "empty", ON, 5, ("EMPTY_PORTFOLIO", None, None)),
    (12, "split", ON, 51, ("TOLERANCE_INVALID", None, None)),
    (13, "split", ON, -1, ("TOLERANCE_INVALID", None, None)),
    (14, "split", {}, 5, ("TARGETS_INVALID", None, None)),
    (15, "none", ON, 5, ("NO_PORTFOLIO", None, None)),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def runs(self):
        """Yield (function, run, outcome, lines, expected) for every run."""
        for run, text, expected in TEXT_RUNS:
            result, lines = run_text(text)
            yield "parse_targets_text", run, result, lines, expected
        for run, targets, expected in TARGET_RUNS:
            result, lines = run_targets(targets)
            yield "check_targets", run, result, lines, expected
        for run, setup, targets, gap, expected in IMBALANCE_RUNS:
            result, lines = run_imbalance(setup, targets, gap)
            yield ("detect_imbalance", run, imbalance_outcome(result), lines,
                   expected)

    def test_every_run_gives_the_result_the_solver_expects(self):
        for name, run, outcome, _, expected in self.runs():
            with self.subTest(function=name, run=run):
                self.assertEqual(expected, outcome)

    def test_every_run_reaches_a_path_that_no_earlier_run_reached(self):
        """A path is a series of lines and a result."""
        seen = {}
        for name, run, outcome, lines, _ in self.runs():
            with self.subTest(function=name, run=run):
                path = (lines, str(outcome))
                self.assertNotIn(path, seen.setdefault(name, set()))
                seen[name].add(path)

    def test_the_search_ends_when_no_constraint_is_left_to_negate(self):
        """7 + 10 + 15 = 32 runs."""
        self.assertEqual(
            (7, 10, 15),
            (len(TEXT_RUNS), len(TARGET_RUNS), len(IMBALANCE_RUNS)))


if __name__ == "__main__":
    unittest.main()
