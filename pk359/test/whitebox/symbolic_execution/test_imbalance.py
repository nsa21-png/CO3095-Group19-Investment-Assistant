"""White-box tests: symbolic execution (user story #17).

Tool: unittest, with sys.settrace to show which lines each test runs. The
path trees below were made by hand: each decision splits a path, and the
path condition is the list of choices taken. One test input is solved for
each path. The tests check the result of every path, and the traces show
that the paths that are said to differ really run different lines.

parse_targets_text (T the text, n the number of pieces)
  T is not text or is blank
  |-- yes: Path 1 (not text) and Path 2 (blank), TARGETS_TEXT_INVALID
  `-- no: piece 1 does not fit the pattern
      |-- yes: Path 3 TARGETS_TEXT_INVALID
      `-- no: n = 1
          |-- yes: Path 4 OK
          `-- no: piece 2 does not fit
              |-- yes: Path 5 TARGETS_TEXT_INVALID
              `-- no: piece 2 has the type of piece 1
                  |-- yes: Path 6 TARGETS_DUPLICATE
                  `-- no: n = 2
                      |-- yes: Path 7 OK
                      `-- no: Path 8 OK (3 pieces; more pieces repeat the
                          same decisions)
  "not text or blank" is one line, so Paths 1 and 2 run the same lines:
  8 paths, 7 different traces.

check_targets (D the dict, K the keys in turn)
  D is not a dict or is empty
  |-- yes: Path 1 (not a dict) and Path 2 (empty), TARGETS_INVALID
  `-- no: key 1 is not an asset type (Path 3 not text, Path 4 text)
      |-- yes: TARGET_TYPE_INVALID
      `-- no: key 2 has the type of key 1
          (the other rounds are the same as the first)
          |-- yes: Path 5 TARGETS_DUPLICATE
          `-- no: value 1 is not a finite number, is below 0 or is
              above 100 (Path 6 not a number, Path 7 below, Path 8 above)
              |-- yes: TARGET_VALUE_INVALID
              `-- no: the total is not 100, give or take 0.05
                  |-- yes: Path 9 TARGETS_SUM_INVALID
                  `-- no: there is one key (Path 10) or two (Path 11): OK
  Paths 3 and 4 are one line, and Paths 6, 7 and 8 are one line, so they
  run the same lines: 11 paths, 7 different traces.

detect_imbalance (P portfolio, T targets, G gap, S the statuses in turn)
  P is None                        yes: Path 1 NO_PORTFOLIO
  T is not valid                   yes: Path 2 the code of check_targets
  G is not a number, is below 0 or is above 50
                                   yes: Path 3 (not a number), Path 4
                                   (below 0) and Path 5 (above 50),
                                   TOLERANCE_INVALID
  P has no holdings                yes: Path 6 EMPTY_PORTFOLIO
  the holdings are worth 0         yes: Path 7 ZERO_VALUE
  for each type (in alphabetical order): over, under or ok
  |-- 3 types: (ok, ok, ok) Path 8, (ok, ok, over) Path 9,
  |            (under, ok, ok) Path 10, (under, over, ok) Path 11
  |-- 1 type held: (ok) Path 12
  `-- 1 type held and 1 type that is only a target: (under, over) Path 13
  Paths 3 and 4 stop on the first line of the condition, so they run the
  same lines. Path 5 goes on to its second line: 13 paths, 12 different
  traces.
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
# Path, text, expected result.
TEXT_PATHS = [
    (1, None, ("TARGETS_TEXT_INVALID", None)),
    (2, "  ", ("TARGETS_TEXT_INVALID", None)),
    (3, "cash", ("TARGETS_TEXT_INVALID", None)),
    (4, "cash=100", ("OK", {"cash": 100.0})),
    (5, "cash=50,x", ("TARGETS_TEXT_INVALID", None)),
    (6, "cash=50,Cash=50", ("TARGETS_DUPLICATE", None)),
    (7, "cash=50,etf=50", ("OK", {"cash": 50.0, "etf": 50.0})),
    (8, "cash=50,etf=30,bond=20",
     ("OK", {"cash": 50.0, "etf": 30.0, "bond": 20.0})),
]
# Path, targets, expected result.
TARGET_PATHS = [
    (1, None, ("TARGETS_INVALID", None)),
    (2, {}, ("TARGETS_INVALID", None)),
    (3, {5: 100}, ("TARGET_TYPE_INVALID", None)),
    (4, {"gold": 100}, ("TARGET_TYPE_INVALID", None)),
    (5, {"cash": 50, "Cash": 50}, ("TARGETS_DUPLICATE", None)),
    (6, {"cash": "x"}, ("TARGET_VALUE_INVALID", None)),
    (7, {"cash": -1}, ("TARGET_VALUE_INVALID", None)),
    (8, {"cash": 101}, ("TARGET_VALUE_INVALID", None)),
    (9, {"cash": 50}, ("TARGETS_SUM_INVALID", None)),
    (10, {"cash": 100}, ("OK", {"cash": 100.0})),
    (11, {"cash": 60, "etf": 40}, ("OK", {"cash": 60.0, "etf": 40.0})),
]
# Path, portfolio, targets, gap, expected
# (code, statuses in alphabetical order of type, largest gap type).
IMBALANCE_PATHS = [
    (1, "none", ON, 5, ("NO_PORTFOLIO", None, None)),
    (2, "split", {}, 5, ("TARGETS_INVALID", None, None)),
    (3, "split", ON, "5", ("TOLERANCE_INVALID", None, None)),
    (4, "split", ON, -1, ("TOLERANCE_INVALID", None, None)),
    (5, "split", ON, 51, ("TOLERANCE_INVALID", None, None)),
    (6, "empty", ON, 5, ("EMPTY_PORTFOLIO", None, None)),
    (7, "zero", {"etf": 100}, 5, ("ZERO_VALUE", None, None)),
    (8, "split", ON, 5, ("OK", ("ok", "ok", "ok"), "bond")),
    (9, "split", {"etf": 44, "bond": 33, "cash": 23}, 5,
     ("OK", ("ok", "ok", "over"), "etf")),
    (10, "split", {"etf": 47, "bond": 36, "cash": 17}, 5,
     ("OK", ("under", "ok", "ok"), "bond")),
    (11, "split", {"etf": 50, "bond": 40, "cash": 10}, 5,
     ("OK", ("under", "over", "ok"), "bond")),
    (12, "one", {"etf": 100}, 5, ("OK", ("ok",), "etf")),
    (13, "one", {"etf": 90, "bond": 10}, 5,
     ("OK", ("under", "over"), "bond")),
]


class TestSymbolicExecution(unittest.TestCase):
    """One case for each path in the symbolic trees."""

    def test_every_text_path_gives_the_expected_result(self):
        for path, text, expected in TEXT_PATHS:
            with self.subTest(path=path):
                self.assertEqual(expected, run_text(text)[0])

    def test_every_targets_path_gives_the_expected_result(self):
        for path, targets, expected in TARGET_PATHS:
            with self.subTest(path=path):
                self.assertEqual(expected, run_targets(targets)[0])

    def test_every_imbalance_path_gives_the_expected_result(self):
        for path, setup, targets, gap, expected in IMBALANCE_PATHS:
            with self.subTest(path=path):
                result, _ = run_imbalance(setup, targets, gap)
                self.assertEqual(expected, imbalance_outcome(result))

    def test_parse_targets_text_has_8_paths_and_7_traces(self):
        traces = {run_text(text)[1] for _, text, _ in TEXT_PATHS}
        self.assertEqual((8, 7), (len(TEXT_PATHS), len(traces)))

    def test_check_targets_has_11_paths_and_7_traces(self):
        traces = {run_targets(targets)[1] for _, targets, _ in TARGET_PATHS}
        self.assertEqual((11, 7), (len(TARGET_PATHS), len(traces)))

    def test_detect_imbalance_has_13_paths_and_12_traces(self):
        traces = {run_imbalance(setup, targets, gap)[1]
                  for _, setup, targets, gap, _ in IMBALANCE_PATHS}
        self.assertEqual((13, 12), (len(IMBALANCE_PATHS), len(traces)))

    def test_paths_that_share_a_trace_are_the_ones_the_trees_name(self):
        by_trace = {}
        for path, text, _ in TEXT_PATHS:
            by_trace.setdefault(("text", run_text(text)[1]), []).append(path)
        for path, targets, _ in TARGET_PATHS:
            by_trace.setdefault(
                ("targets", run_targets(targets)[1]), []).append(path)
        for path, setup, targets, gap, _ in IMBALANCE_PATHS:
            by_trace.setdefault(
                ("imbalance", run_imbalance(setup, targets, gap)[1]),
                []).append(path)
        shared = sorted(group for group in by_trace.values()
                        if len(group) > 1)
        self.assertEqual([[1, 2], [1, 2], [3, 4], [3, 4], [6, 7, 8]],
                         shared)


if __name__ == "__main__":
    unittest.main()
