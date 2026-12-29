"""White-box tests: symbolic execution.

Tool: unittest, with path conditions worked out by hand. Each function is
run with symbols for its inputs. Every decision splits the path in two
(yes branch first), and the path condition of each leaf is solved to give a
real input. Compound decisions are treated as one decision here ("the name
is bad" is a not text, b blank or c too long). Condition testing covers
their parts. A loop is unrolled to a bound of 2 passes, which is enough to
show the loop doing nothing, running once and running again. n is the
number of items in the loop.

portfolio_to_dict: no decisions. One path, tried with n = 0, 1 and 2.
  Path 1 n=0, Path 2 n=1, Path 3 n=2

holding_from_dict (R raw, S symbol, A asset type, Q quantity, C cost)
  R is not an object
  |-- yes: Path 1 HOLDING_NOT_OBJECT
  `-- no: S is bad
      |-- yes: Path 2 SYMBOL_INVALID
      `-- no: A is unknown
          |-- yes: Path 3 ASSET_TYPE_INVALID
          `-- no: Q is not above 0
              |-- yes: Path 4 QUANTITY_INVALID
              `-- no: C is not above 0
                  |-- yes: Path 5 COST_INVALID
                  `-- no: Path 6 OK

portfolio_from_dict (E entry, N name, T account, U currency, H holdings,
                     n their number)
  E is not an object      yes: Path 1 ENTRY_NOT_OBJECT
  N is bad                yes: Path 2 NAME_INVALID
  T is unknown            yes: Path 3 ACCOUNT_TYPE_INVALID
  U is unsupported        yes: Path 4 CURRENCY_UNSUPPORTED
  H is not a list         yes: Path 5 HOLDINGS_INVALID
  n > 50                  yes: Path 6 HOLDING_LIMIT
  (all no) loop over H:
  |-- n = 0: Path 7 OK
  |-- n = 1: holding 1 is bad
  |   |-- yes: Path 8 (its code)
  |   `-- no: Path 9 OK  (holding 1 repeated is impossible: the
  |                       portfolio is empty, so that path has no input)
  `-- n = 2: holding 1 is good, holding 2 is bad
      |-- yes: Path 10 (its code)
      `-- no: symbol 2 = symbol 1
          |-- yes: Path 11 DUPLICATE_SYMBOL
          `-- no: Path 12 OK

parse_portfolio_json (X text, V version, L the list, n its length)
  X is blank              yes: Path 1 EMPTY_FILE
  X is not JSON           yes: Path 2 CORRUPT_JSON
  data is not an object   yes: Path 3 BAD_FORMAT
  V is not a whole number yes: Path 4 VERSION_MISSING
  V > 1                   yes: Path 5 NEWER_VERSION
  V < 1                   yes: Path 6 BAD_VERSION
  L is not a list         yes: Path 7 BAD_FORMAT
  n > 10                  yes: Path 8 TOO_MANY_PORTFOLIOS
  (all no) loop over L:
  |-- n = 0: Path 9 OK
  |-- n = 1: entry 1 is bad
  |   |-- yes: Path 10 (its code, ":0")
  |   `-- no: Path 11 OK  (a repeated name in entry 1 is impossible)
  `-- n = 2: entry 1 is good, entry 2 is bad
      |-- yes: Path 12 (its code, ":1")
      `-- no: name 2 = name 1 (ignoring letter case)
          |-- yes: Path 13 DUPLICATE_NAME:1
          `-- no: Path 14 OK

save_portfolios (P path, D portfolios, n their number)
  P is bad                yes: Path 1 PATH_INVALID
  D is not a dict         yes: Path 2 PORTFOLIOS_INVALID
  n > 10                  yes: Path 3 TOO_MANY_PORTFOLIOS
  (all no) loop over D, with v the value and k the key:
  |-- n = 1 or 2, value 1 is not a Portfolio: Path 4 PORTFOLIO_INVALID
  |-- value 1 is good, key 1 is not its name: Path 5 NAME_MISMATCH
  |-- n = 2, value 2 is not a Portfolio:      Path 6 PORTFOLIO_INVALID
  |-- n = 2, key 2 is not its name:           Path 7 NAME_MISMATCH
  `-- the loop ends (n = 0, 1 or 2), then the same tail for each n:
      P is a directory                  Path a PATH_IS_DIRECTORY
      folder part is missing            Path b FOLDER_MISSING
      file exists, cannot be written    Path c READ_ONLY
      the write raises an error         Path d WRITE_FAILED
      none of these                     Path e OK
  n = 0 gives Paths 8 to 12 (a to e), n = 1 gives 13 to 17, n = 2 gives
  18 to 22.

load_portfolios (P path, F the file, S its size)
  P is bad                yes: Path 1 PATH_INVALID
  P does not end in .json yes: Path 2 NOT_JSON_FILE
  F does not exist        yes: Path 3 NO_FILE
  P is a directory        yes: Path 4 PATH_IS_DIRECTORY
  S = 0                   yes: Path 5 EMPTY_FILE
  S > 1,000,000           yes: Path 6 FILE_TOO_LARGE
  reading raises UnicodeDecodeError   Path 7 NOT_TEXT
  reading raises OSError              Path 8 READ_FAILED
  reading works: the text goes to parse_portfolio_json (its Paths 1 to
  14 decide the result)               Path 9

The solution to each path condition is in the tables below. The only paths
with no solution are the repeats in the first pass of a loop, which are
named in the trees. In all, there are 3 + 6 + 12 + 14 + 22 + 9 = 66 paths.
"""

import contextlib
import json
import os
import tempfile
import unittest
from unittest import mock

from investment_assistant.portfolio import (
    Holding, Portfolio, holding_from_dict, load_portfolios,
    parse_portfolio_json, portfolio_from_dict, portfolio_to_dict,
    save_portfolios)


def holding(i=0, **changes):
    """Return a valid stored holding whose symbol is S<i>."""
    raw = {"symbol": "S" + str(i), "asset_type": "etf", "quantity": 2,
           "average_cost": 3.5}
    raw.update(changes)
    return raw


def entry(name="Main", holdings=None, **changes):
    """Return a valid stored portfolio (one holding unless given)."""
    raw = {"name": name, "account_type": "ISA", "base_currency": "GBP",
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
    """Return a GBP portfolio with count holdings named S0, S1, ..."""
    result = Portfolio(name, "ISA", "GBP")
    for i in range(count):
        result.holdings["S" + str(i)] = Holding("S" + str(i), "stock", 1, 2)
    return result


SETS = {
    "n0": {}, "n1": {"Main": portfolio()},
    "n2": {"Main": portfolio(), "Kids": portfolio("Kids")},
    "n11": {"P" + str(i): portfolio("P" + str(i), 0) for i in range(11)},
    "not dict": [portfolio()],
    "v1 bad": {"Main": "x"},
    "k1 wrong": {"Other": portfolio()},
    "v2 bad": {"Main": portfolio(), "Kids": "x"},
    "k2 wrong": {"Main": portfolio(), "Other": portfolio("Kids")},
}
TAILS = {"directory": ("directory", ""), "no folder": ("no folder", ""),
         "read-only": ("read-only", "read-only"),
         "write fails": ("new", "open fails"), "ok": ("new", "")}
TAIL_CODES = {"directory": "PATH_IS_DIRECTORY",
              "no folder": "FOLDER_MISSING", "read-only": "READ_ONLY",
              "write fails": "WRITE_FAILED", "ok": "OK"}


def tail_paths(first, size, count):
    """Return the five tail paths (a to e) for a set of portfolios.

    count is the number of portfolios that the saved file should hold.
    """
    kinds = ["directory", "no folder", "read-only", "write fails", "ok"]
    return [(first + i, (SETS[size],) + TAILS[kind],
             (TAIL_CODES[kind], count if kind == "ok" else None))
            for i, kind in enumerate(kinds)]


# Each table is (path number, solution, expected result).
PATHS = {
    "portfolio_to_dict": [
        (1, (portfolio(count=0),), []),
        (2, (portfolio(count=1),), ["S0"]),
        (3, (portfolio(count=2),), ["S0", "S1"]),
    ],
    "holding_from_dict": [
        (1, ([],), "HOLDING_NOT_OBJECT"),
        (2, (holding(symbol="vusa"),), "SYMBOL_INVALID"),
        (3, (holding(asset_type="gold"),), "ASSET_TYPE_INVALID"),
        (4, (holding(quantity=0),), "QUANTITY_INVALID"),
        (5, (holding(average_cost=0),), "COST_INVALID"),
        (6, (holding(),), "OK"),
    ],
    "portfolio_from_dict": [
        (1, (5,), "ENTRY_NOT_OBJECT"),
        (2, (entry(name=" "),), "NAME_INVALID"),
        (3, (entry(account_type="PENSION"),), "ACCOUNT_TYPE_INVALID"),
        (4, (entry(base_currency="JPY"),), "CURRENCY_UNSUPPORTED"),
        (5, (dict(entry(), holdings=None),), "HOLDINGS_INVALID"),
        (6, (entry(holdings=[holding(i) for i in range(51)]),),
         "HOLDING_LIMIT"),
        (7, (entry(holdings=[]),), "OK"),
        (8, (entry(holdings=[holding(quantity=0)]),), "QUANTITY_INVALID"),
        (9, (entry(holdings=[holding()]),), "OK"),
        (10, (entry(holdings=[holding(0), holding(1, average_cost=0)]),),
         "COST_INVALID"),
        (11, (entry(holdings=[holding(0), holding(0)]),),
         "DUPLICATE_SYMBOL"),
        (12, (entry(holdings=[holding(0), holding(1)]),), "OK"),
    ],
    "parse_portfolio_json": [
        (1, ("",), "EMPTY_FILE"),
        (2, ("{oops",), "CORRUPT_JSON"),
        (3, ("[]",), "BAD_FORMAT"),
        (4, (text(version="1"),), "VERSION_MISSING"),
        (5, (text(version=2),), "NEWER_VERSION"),
        (6, (text(version=0),), "BAD_VERSION"),
        (7, (text(portfolios="x"),), "BAD_FORMAT"),
        (8, (text([entry("P" + str(i)) for i in range(11)]),),
         "TOO_MANY_PORTFOLIOS"),
        (9, (text([]),), "OK"),
        (10, (text([entry(base_currency="X")]),),
         "CURRENCY_UNSUPPORTED:0"),
        (11, (text([entry()]),), "OK"),
        (12, (text([entry(), entry("Other", account_type="X")]),),
         "ACCOUNT_TYPE_INVALID:1"),
        (13, (text([entry(), entry("MAIN")]),), "DUPLICATE_NAME:1"),
        (14, (text([entry(), entry("Other")]),), "OK"),
    ],
    # Solution: (portfolios, path kind, patch). Result: (code, number of
    # portfolios in the saved file, or None when there is no saved file).
    "save_portfolios": (
        [(1, (SETS["n1"], "none", ""), ("PATH_INVALID", None)),
         (2, (SETS["not dict"], "new", ""), ("PORTFOLIOS_INVALID", None)),
         (3, (SETS["n11"], "new", ""), ("TOO_MANY_PORTFOLIOS", None)),
         (4, (SETS["v1 bad"], "new", ""), ("PORTFOLIO_INVALID", None)),
         (5, (SETS["k1 wrong"], "new", ""), ("NAME_MISMATCH", None)),
         (6, (SETS["v2 bad"], "new", ""), ("PORTFOLIO_INVALID", None)),
         (7, (SETS["k2 wrong"], "new", ""), ("NAME_MISMATCH", None))]
        + tail_paths(8, "n0", 0) + tail_paths(13, "n1", 1)
        + tail_paths(18, "n2", 2)),
    "load_portfolios": [
        (1, (b"", "none", ""), "PATH_INVALID"),
        (2, (b"x", "txt", ""), "NOT_JSON_FILE"),
        (3, (b"x", "missing", ""), "NO_FILE"),
        (4, (b"x", "directory", ""), "PATH_IS_DIRECTORY"),
        (5, (b"", "json", ""), "EMPTY_FILE"),
        (6, (b" " * 1_000_001, "json", ""), "FILE_TOO_LARGE"),
        (7, (b"\xff\xfe", "json", ""), "NOT_TEXT"),
        (8, (text().encode(), "json", "open fails"), "READ_FAILED"),
        (9, (text().encode(), "json", ""), "OK"),
    ],
}


def run_save(solution):
    """Run save_portfolios for a solution, return (code, saved count)."""
    portfolios, path_kind, patch = solution
    with tempfile.TemporaryDirectory() as folder:
        saved = os.path.join(folder, "saved.json")
        path = {"new": saved, "read-only": saved, "directory": folder,
                "no folder": os.path.join(folder, "nope", "saved.json"),
                "none": None}[path_kind]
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
        names = {"json": "a.json", "txt": "a.txt"}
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


class TestSymbolicPaths(unittest.TestCase):
    """One test for every function. Each path of it is one subtest."""

    def check(self, function_name):
        """Run every path of a function and compare with the table."""
        for number, solution, expected in PATHS[function_name]:
            with self.subTest(path=number):
                self.assertEqual(
                    expected, outcome(function_name, solution))

    def test_portfolio_to_dict_paths(self):
        """Paths 1 to 3: the loop runs 0, 1 and 2 times."""
        self.check("portfolio_to_dict")

    def test_holding_from_dict_paths(self):
        """Paths 1 to 6."""
        self.check("holding_from_dict")

    def test_portfolio_from_dict_paths(self):
        """Paths 1 to 12."""
        self.check("portfolio_from_dict")

    def test_parse_portfolio_json_paths(self):
        """Paths 1 to 14."""
        self.check("parse_portfolio_json")

    def test_save_portfolios_paths(self):
        """Paths 1 to 22."""
        self.check("save_portfolios")

    def test_load_portfolios_paths(self):
        """Paths 1 to 9."""
        self.check("load_portfolios")

    def test_the_tables_hold_every_path_of_the_trees(self):
        """3 + 6 + 12 + 14 + 22 + 9 = 66 paths, each numbered once."""
        counts = {name: [row[0] for row in rows]
                  for name, rows in PATHS.items()}
        for name, numbers in counts.items():
            with self.subTest(function=name):
                self.assertEqual(
                    list(range(1, len(numbers) + 1)), numbers)
        self.assertEqual(66, sum(len(rows) for rows in PATHS.values()))

    def test_saved_file_of_a_tail_path_has_the_right_portfolios(self):
        """Paths 12, 17 and 22 write 0, 1 and 2 portfolios."""
        counts = {number: expected for number, _, expected
                  in PATHS["save_portfolios"] if number in (12, 17, 22)}
        self.assertEqual(
            {12: ("OK", 0), 17: ("OK", 1), 22: ("OK", 2)}, counts)


if __name__ == "__main__":
    unittest.main()
