"""White-box tests: concolic testing.

Tool: unittest, with constraints negated and solved by hand. Each function
is run with real inputs while its path condition is recorded. One
constraint is then negated and solved to give an input for a new path. The
search stops when every constraint of every run has been negated or has no
solution. The tests run every input, compare the result with the one the
solver expects, and trace each run with sys.settrace to show that every run
reaches a path that no earlier run reached.

A loop is unrolled to a bound of 2 passes. The constraint "the loop ends
after pass 1" is negated once, to give pass 2, and the search stops there.
Compound decisions are one constraint (for example "the name is good"),
as in the symbolic execution tests.

Constraints of the starting input, in order:

portfolio_to_dict   c1 holdings has an item (pass 1)   c2 the loop ends
holding_from_dict   c1 raw is an object   c2 symbol is good
                    c3 asset type is known   c4 quantity is above 0
                    c5 cost is above 0
portfolio_from_dict c1 entry is an object   c2 name is good
                    c3 account type is known   c4 currency is supported
                    c5 holdings is a list   c6 n <= 50
                    c7 the loop starts   c8 holding 1 is good
                    c9 symbol 1 is new   c10 the loop ends
parse_portfolio_json c1 text is not blank   c2 text is JSON
                    c3 data is an object   c4 version is a whole number
                    c5 version <= 1   c6 version >= 1   c7 list is a list
                    c8 n <= 10   c9 the loop starts   c10 entry 1 is good
                    c11 name 1 is new   c12 the loop ends
save_portfolios     c1 path is good   c2 portfolios is a dict   c3 n <= 10
                    c4 the loop starts   c5 value 1 is a Portfolio
                    c6 key 1 is its name   c7 the loop ends
                    c8 path is not a directory   c9 folder exists
                    c10 file is not read-only   c11 the write works
load_portfolios     c1 path is good   c2 ends in .json   c3 file exists
                    c4 not a directory   c5 size is not 0
                    c6 size <= 1,000,000   c7 the read works

The result of each run is in the tables below. A negation with no solution
is named here and has no run: c9 of portfolio_from_dict and c11 of
parse_portfolio_json (an empty portfolio or list cannot already hold the
first symbol or name). After the last run there are no constraints left to
negate, and the runs reach the same 3 + 6 + 12 + 14 + 22 + 9 = 66 paths as
symbolic execution.
"""

import contextlib
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

from investment_assistant.portfolio import (
    Holding, Portfolio, holding_from_dict, load_portfolios,
    parse_portfolio_json, portfolio_from_dict, portfolio_to_dict,
    save_portfolios)


def holding(symbol="VUSA", **changes):
    """Return a valid stored holding."""
    raw = {"symbol": symbol, "asset_type": "etf", "quantity": 10,
           "average_cost": 50.0}
    raw.update(changes)
    return raw


def entry(name="Main", holdings=None, **changes):
    """Return a valid stored portfolio (one holding unless given)."""
    raw = {"name": name, "account_type": "GIA", "base_currency": "USD",
           "holdings": [holding()] if holdings is None else holdings}
    raw.update(changes)
    return raw


def text(entries=None, **changes):
    """Return the text of a saved file (one entry unless given)."""
    data = {"version": 1,
            "portfolios": [entry()] if entries is None else entries}
    data.update(changes)
    return json.dumps(data)


def portfolio(name="Main", count=1):
    """Return a GBP portfolio with count holdings named H0, H1, ..."""
    result = Portfolio(name, "GIA", "GBP")
    for i in range(count):
        result.holdings["H" + str(i)] = Holding("H" + str(i), "fund", 4, 9.5)
    return result


SETS = {
    "n0": {}, "n1": {"Main": portfolio()},
    "n2": {"Main": portfolio(), "Kids": portfolio("Kids")},
    "n11": {"P" + str(i): portfolio("P" + str(i), 0) for i in range(11)},
    "not dict": [portfolio()],
    "v1 bad": {"Main": 7},
    "k1 wrong": {"Other": portfolio()},
    "v2 bad": {"Main": portfolio(), "Kids": 7},
    "k2 wrong": {"Main": portfolio(), "Other": portfolio("Kids")},
}

# Each table row is (run, negated constraint, solution, expected result).
RUNS = {
    "portfolio_to_dict": [
        (1, "start", (portfolio(count=1),), ["H0"]),
        (2, "c2 of run 1 (the loop goes on)", (portfolio(count=2),),
         ["H0", "H1"]),
        (3, "c1 of run 1 (the loop does not start)",
         (portfolio(count=0),), []),
    ],
    "holding_from_dict": [
        (1, "start", (holding(),), "OK"),
        (2, "c5 of run 1", (holding(average_cost=0),), "COST_INVALID"),
        (3, "c4 of run 1", (holding(quantity=0),), "QUANTITY_INVALID"),
        (4, "c3 of run 1", (holding(asset_type="gold"),),
         "ASSET_TYPE_INVALID"),
        (5, "c2 of run 1", (holding(symbol="x y"),), "SYMBOL_INVALID"),
        (6, "c1 of run 1", ("VUSA",), "HOLDING_NOT_OBJECT"),
    ],
    "portfolio_from_dict": [
        (1, "start", (entry(),), "OK"),
        (2, "c10 of run 1 (the loop goes on)",
         (entry(holdings=[holding(), holding("AAPL")]),), "OK"),
        (3, "c9 of run 2",
         (entry(holdings=[holding(), holding()]),), "DUPLICATE_SYMBOL"),
        (4, "c8 of run 2",
         (entry(holdings=[holding(), holding("AAPL", quantity=-1)]),),
         "QUANTITY_INVALID"),
        (5, "c7 of run 1 (the loop does not start)",
         (entry(holdings=[]),), "OK"),
        (6, "c8 of run 1",
         (entry(holdings=[holding(asset_type="gold")]),),
         "ASSET_TYPE_INVALID"),
        (7, "c6 of run 1",
         (entry(holdings=[holding("S" + str(i)) for i in range(51)]),),
         "HOLDING_LIMIT"),
        (8, "c5 of run 1", (dict(entry(), holdings="VUSA"),),
         "HOLDINGS_INVALID"),
        (9, "c4 of run 1", (entry(base_currency="JPY"),),
         "CURRENCY_UNSUPPORTED"),
        (10, "c3 of run 1", (entry(account_type="PENSION"),),
         "ACCOUNT_TYPE_INVALID"),
        (11, "c2 of run 1", (entry(name="  "),), "NAME_INVALID"),
        (12, "c1 of run 1", ([entry()],), "ENTRY_NOT_OBJECT"),
    ],
    "parse_portfolio_json": [
        (1, "start", (text(),), "OK"),
        (2, "c12 of run 1 (the loop goes on)",
         (text([entry(), entry("Other")]),), "OK"),
        (3, "c11 of run 2", (text([entry(), entry("main")]),),
         "DUPLICATE_NAME:1"),
        (4, "c10 of run 2",
         (text([entry(), entry("Other", base_currency="JPY")]),),
         "CURRENCY_UNSUPPORTED:1"),
        (5, "c9 of run 1 (the loop does not start)", (text([]),), "OK"),
        (6, "c10 of run 1", (text([entry(name="")]),), "NAME_INVALID:0"),
        (7, "c8 of run 1",
         (text([entry("P" + str(i)) for i in range(11)]),),
         "TOO_MANY_PORTFOLIOS"),
        (8, "c7 of run 1", (text(portfolios={"Main": entry()}),),
         "BAD_FORMAT"),
        (9, "c6 of run 1", (text(version=-1),), "BAD_VERSION"),
        (10, "c5 of run 1", (text(version=5),), "NEWER_VERSION"),
        (11, "c4 of run 1", (text(version=1.5),), "VERSION_MISSING"),
        (12, "c3 of run 1", ("null",), "BAD_FORMAT"),
        (13, "c2 of run 1", (text()[:-5],), "CORRUPT_JSON"),
        (14, "c1 of run 1", ("   ",), "EMPTY_FILE"),
    ],
    # Solution: (portfolios, path kind, patch). Result: (code, number of
    # portfolios in the saved file, or None when there is no saved file).
    "save_portfolios": [
        (1, "start", (SETS["n1"], "new", ""), ("OK", 1)),
        (2, "c11 of run 1", (SETS["n1"], "new", "open fails"),
         ("WRITE_FAILED", None)),
        (3, "c10 of run 1", (SETS["n1"], "read-only", "read-only"),
         ("READ_ONLY", None)),
        (4, "c9 of run 1", (SETS["n1"], "no folder", ""),
         ("FOLDER_MISSING", None)),
        (5, "c8 of run 1", (SETS["n1"], "directory", ""),
         ("PATH_IS_DIRECTORY", None)),
        (6, "c7 of run 1 (the loop goes on)", (SETS["n2"], "new", ""),
         ("OK", 2)),
        (7, "c11 of run 6", (SETS["n2"], "new", "open fails"),
         ("WRITE_FAILED", None)),
        (8, "c10 of run 6", (SETS["n2"], "read-only", "read-only"),
         ("READ_ONLY", None)),
        (9, "c9 of run 6", (SETS["n2"], "no folder", ""),
         ("FOLDER_MISSING", None)),
        (10, "c8 of run 6", (SETS["n2"], "directory", ""),
         ("PATH_IS_DIRECTORY", None)),
        (11, "c6 of pass 2 of run 6", (SETS["k2 wrong"], "new", ""),
         ("NAME_MISMATCH", None)),
        (12, "c5 of pass 2 of run 6", (SETS["v2 bad"], "new", ""),
         ("PORTFOLIO_INVALID", None)),
        (13, "c6 of run 1", (SETS["k1 wrong"], "new", ""),
         ("NAME_MISMATCH", None)),
        (14, "c5 of run 1", (SETS["v1 bad"], "new", ""),
         ("PORTFOLIO_INVALID", None)),
        (15, "c4 of run 1 (the loop does not start)",
         (SETS["n0"], "new", ""), ("OK", 0)),
        (16, "c11 of run 15", (SETS["n0"], "new", "open fails"),
         ("WRITE_FAILED", None)),
        (17, "c10 of run 15", (SETS["n0"], "read-only", "read-only"),
         ("READ_ONLY", None)),
        (18, "c9 of run 15", (SETS["n0"], "no folder", ""),
         ("FOLDER_MISSING", None)),
        (19, "c8 of run 15", (SETS["n0"], "directory", ""),
         ("PATH_IS_DIRECTORY", None)),
        (20, "c3 of run 1", (SETS["n11"], "new", ""),
         ("TOO_MANY_PORTFOLIOS", None)),
        (21, "c2 of run 1", (SETS["not dict"], "new", ""),
         ("PORTFOLIOS_INVALID", None)),
        (22, "c1 of run 1", (SETS["n1"], "blank", ""),
         ("PATH_INVALID", None)),
    ],
    "load_portfolios": [
        (1, "start", (text().encode(), "json", ""), "OK"),
        (2, "c7 of run 1 (the file is not UTF-8)",
         (b"\xc3\x28", "json", ""), "NOT_TEXT"),
        (3, "c7 of run 1 (the system cannot read it)",
         (text().encode(), "json", "open fails"), "READ_FAILED"),
        (4, "c6 of run 1", (b" " * 2_000_000, "json", ""),
         "FILE_TOO_LARGE"),
        (5, "c5 of run 1", (b"", "json", ""), "EMPTY_FILE"),
        (6, "c4 of run 1", (b"x", "directory", ""), "PATH_IS_DIRECTORY"),
        (7, "c3 of run 1", (b"x", "missing", ""), "NO_FILE"),
        (8, "c2 of run 1", (text().encode(), "csv", ""), "NOT_JSON_FILE"),
        (9, "c1 of run 1", (b"", "none", ""), "PATH_INVALID"),
    ],
}
PATH_COUNTS = {
    "portfolio_to_dict": 3, "holding_from_dict": 6,
    "portfolio_from_dict": 12, "parse_portfolio_json": 14,
    "save_portfolios": 22, "load_portfolios": 9}


def run_save(solution):
    """Run save_portfolios for a solution, return (code, saved count)."""
    portfolios, path_kind, patch = solution
    with tempfile.TemporaryDirectory() as folder:
        saved = os.path.join(folder, "saved.json")
        path = {"new": saved, "read-only": saved, "directory": folder,
                "no folder": os.path.join(folder, "nope", "saved.json"),
                "blank": "  "}[path_kind]
        if path_kind == "read-only":
            with open(saved, "w") as handle:
                handle.write("old")
        with contextlib.ExitStack() as stack:
            if patch == "read-only":
                stack.enter_context(mock.patch(
                    "os.access", return_value=False))
            if patch == "open fails":
                stack.enter_context(mock.patch(
                    "investment_assistant.portfolio.open",
                    side_effect=OSError, create=True))
            code = save_portfolios(portfolios, path)
        count = None
        if os.path.isfile(saved):
            try:
                with open(saved, encoding="utf-8") as handle:
                    count = len(json.load(handle)["portfolios"])
            except ValueError:
                count = None
        return code, count


def run_load(solution):
    """Run load_portfolios for a solution, return its code."""
    content, path_kind, patch = solution
    with tempfile.TemporaryDirectory() as folder:
        names = {"json": "a.json", "csv": "a.csv"}
        path = {"none": None, "missing": os.path.join(folder, "a.json"),
                "directory": os.path.join(folder, "d.json")}.get(path_kind)
        if path_kind in names:
            path = os.path.join(folder, names[path_kind])
            with open(path, "wb") as handle:
                handle.write(content)
        if path_kind == "directory":
            os.mkdir(path)
        with contextlib.ExitStack() as stack:
            if patch == "open fails":
                stack.enter_context(mock.patch(
                    "investment_assistant.portfolio.open",
                    side_effect=OSError, create=True))
            return load_portfolios(path)[0]


def outcome(function_name, solution):
    """Run a function on a solution and return what the table expects."""
    if function_name == "portfolio_to_dict":
        return [h["symbol"] for h in
                portfolio_to_dict(*solution)["holdings"]]
    if function_name == "holding_from_dict":
        return holding_from_dict(*solution)[0]
    if function_name == "portfolio_from_dict":
        return portfolio_from_dict(*solution)[0]
    if function_name == "parse_portfolio_json":
        return parse_portfolio_json(*solution)[0]
    if function_name == "save_portfolios":
        return run_save(solution)
    return run_load(solution)


def trace_path(function_name, solution):
    """Run a solution and return the line numbers the function ran.

    The trace function that was set before (for example by coverage.py) is
    put back afterwards.
    """
    lines = []

    def on_line(frame, event, argument):
        if event == "line":
            lines.append(frame.f_lineno)
        return on_line

    def on_call(frame, event, argument):
        code = frame.f_code
        if (code.co_name == function_name
                and code.co_filename.endswith("portfolio.py")):
            return on_line
        return None

    previous = sys.gettrace()
    sys.settrace(on_call)
    try:
        outcome(function_name, solution)
    finally:
        sys.settrace(previous)
    return tuple(lines)


class TestConcolicRuns(unittest.TestCase):
    """One test for every function. Each run of it is one subtest."""

    def check(self, function_name):
        """Run every run of a function and compare with the table."""
        for run, negated, solution, expected in RUNS[function_name]:
            with self.subTest(run=run, negated=negated):
                self.assertEqual(
                    expected, outcome(function_name, solution))

    def test_portfolio_to_dict_runs(self):
        """Runs 1 to 3."""
        self.check("portfolio_to_dict")

    def test_holding_from_dict_runs(self):
        """Runs 1 to 6."""
        self.check("holding_from_dict")

    def test_portfolio_from_dict_runs(self):
        """Runs 1 to 12."""
        self.check("portfolio_from_dict")

    def test_parse_portfolio_json_runs(self):
        """Runs 1 to 14."""
        self.check("parse_portfolio_json")

    def test_save_portfolios_runs(self):
        """Runs 1 to 22."""
        self.check("save_portfolios")

    def test_load_portfolios_runs(self):
        """Runs 1 to 9."""
        self.check("load_portfolios")

    def test_every_run_reaches_a_path_no_earlier_run_reached(self):
        """The traces of the runs of one function are all different."""
        for function_name, rows in RUNS.items():
            seen = {}
            for run, negated, solution, _ in rows:
                trace = trace_path(function_name, solution)
                with self.subTest(function=function_name, run=run):
                    self.assertNotIn(trace, seen.values())
                seen[run] = trace

    def test_runs_reach_as_many_paths_as_symbolic_execution_found(self):
        """3 + 6 + 12 + 14 + 22 + 9 = 66 paths in all."""
        for function_name, rows in RUNS.items():
            traces = {trace_path(function_name, solution)
                      for _, _, solution, _ in rows}
            with self.subTest(function=function_name):
                self.assertEqual(
                    PATH_COUNTS[function_name], len(traces))
        self.assertEqual(66, sum(PATH_COUNTS.values()))

    def test_runs_are_numbered_in_order(self):
        """Each table counts runs from 1 with no gaps."""
        for function_name, rows in RUNS.items():
            with self.subTest(function=function_name):
                self.assertEqual(
                    list(range(1, len(rows) + 1)), [r[0] for r in rows])


if __name__ == "__main__":
    unittest.main()
