"""White-box tests: symbolic execution (user story #14).

Tool: unittest, with path conditions worked out by hand. Each function is
run with symbols for its inputs. Every decision splits the path in two (yes
branch first), and the path condition of each leaf is solved to give a real
input. A compound decision is treated as one decision ("the price is not
valid" is not finite or not above 0). The test then runs every solution and
traces it with sys.settrace, to show that each path runs a different series
of lines.

The loops in update_prices and parse_prices_csv are unrolled. A path is
followed through the first pass and, where the loop can end or go on, one
more pass. Loops can run up to 50 and 1000 times, so the tree is bounded;
the loop tests check the larger counts.

update_prices (P portfolio, D prices, s skip_unknown, items of D)
  P is None                              yes: Path 1 NO_PORTFOLIO
  D is not a dict or is empty            yes: Path 2 PRICES_INVALID
  pass 1: the lookup of the symbol fails
  |-- yes: s is on
  |   |-- yes: skipped, the loop ends: Path 3 OK, 0 set
  |   `-- no: Path 4 (NOT_HELD or SYMBOL_NOT_TEXT, from the lookup)
  `-- no: the holding is cash
      |-- yes: Path 5 CASH_PRICE_FIXED
      `-- no: the price is not valid
          |-- yes: Path 6 PRICE_INVALID
          `-- no: it is not in "clean" yet (always true in pass 1)
              |-- the loop ends: Path 7 OK, 1 set
              `-- pass 2 with a second item: the symbol is in clean
                  |-- yes: Path 8 DUPLICATE_SYMBOL
                  `-- no: Path 9 OK, 2 set
  Pass 2 repeats the decisions of pass 1, so they add no new lines.

parse_prices_csv (T text, rows of T)
  T is not text                          yes: Path 1 CSV_NOT_TEXT
  T has no rows
  |-- yes: Path 2 CSV_EMPTY
  `-- no: row 1 is blank
      |-- yes: the loop goes on. The text has no other rows: Path 3
      |        CSV_EMPTY
      `-- no: the header is wrong
          |-- yes: Path 4 CSV_HEADER_INVALID
          `-- no: the header is read. There is no other row
              |-- yes: Path 5 CSV_NO_PRICES
              `-- no: the reader fails
                  |-- yes: Path 6 CSV_INVALID
                  `-- no: row 2 is blank
                      |-- yes: Path 7 OK (a blank row is skipped, then a
                      |        valid row 3)
                      `-- no: row 2 has not 2 cells
                          |-- yes: Path 8 CSV_ROW_INVALID
                          `-- no: the symbol does not fit
                              |-- yes: Path 9 SYMBOL_INVALID
                              `-- no: the symbol was read already
                                  |-- yes: Path 10 DUPLICATE_SYMBOL
                                  `-- no: the price is not in digits
                                      |-- yes: Path 11 PRICE_INVALID
                                      `-- no: the price is not above 0
                                          |-- yes: Path 12 PRICE_INVALID
                                          `-- no: 1000 prices are read
                                              |-- yes: Path 13
                                              |        TOO_MANY_ROWS
                                              `-- no: Path 14 OK
  (Path 7 and path 14 are both OK. Path 7 runs the "blank row" line, so
  the traces differ.)

load_prices_csv (P portfolio, F path, f the file)
  P is None                              yes: Path 1 NO_PORTFOLIO
  F is not text or is blank              yes: Path 2 PATH_INVALID
  F does not end in .csv                 yes: Path 3 NOT_CSV_FILE
  F does not exist                       yes: Path 4 NO_FILE
  F is a folder                          yes: Path 5 PATH_IS_DIRECTORY
  f has size 0                           yes: Path 6 EMPTY_FILE
  f is above the size limit              yes: Path 7 FILE_TOO_LARGE
  reading f
  |-- raises UnicodeDecodeError: Path 8 NOT_TEXT
  |-- raises OSError: Path 9 READ_FAILED
  `-- works: parse_prices_csv gives an error
      |-- yes: Path 10 (the code of the parser, 0 set)
      `-- no: Path 11 (the result of update_prices)
"""

import copy
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

from investment_assistant import portfolio as portfolio_module
from investment_assistant.portfolio import Holding, Portfolio

HEADER = "symbol,price\n"


def make_portfolio(setup):
    """Return a portfolio that holds A, B and cash, or None."""
    if setup == "none":
        return None
    portfolio = Portfolio("Main", "GIA", "GBP")
    portfolio.holdings["A"] = Holding("A", "stock", 2, 5.0)
    portfolio.holdings["B"] = Holding("B", "etf", 3, 4.0)
    portfolio.holdings["CASH"] = Holding("CASH", "cash", 9, 1.0)
    return portfolio


def many_rows(count):
    """Return CSV text with a header and `count` rows."""
    return HEADER + "".join("S%d,1\n" % index for index in range(count))


def trace(function, call, patch=None):
    """Run the function; return (result, lines run inside it).

    The function is first run once without the trace, on a copy of the
    arguments. A coverage tool (coverage.py) cannot see the lines that run
    under sys.settrace, so this run is the one it counts. The tracer that
    was set before the call is put back afterwards, so coverage.py keeps
    working for the tests that follow.
    """
    if patch is None:
        function(*copy.deepcopy(call))
    else:
        with patch:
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
        if patch is None:
            result = function(*call)
        else:
            with patch:
                result = function(*call)
    finally:
        sys.settrace(previous)
    return result, tuple(lines)


def prepare_file(spec, folder):
    """Return (portfolio, path, patch) for a load_prices_csv path."""
    portfolio = make_portfolio("none" if spec == "none" else "held")
    patch = None
    path = os.path.join(folder, "p.csv")
    if spec in ("ok", "read_fails", "none"):
        with open(path, "w", newline="") as handle:
            handle.write(HEADER + "A,1\n")
        if spec == "read_fails":
            patch = mock.patch("builtins.open", side_effect=OSError)
    elif spec == "bad_content":
        with open(path, "w", newline="") as handle:
            handle.write("a,b\n")
    elif spec == "not_text":
        with open(path, "wb") as handle:
            handle.write(b"\xff\xfe\x00")
    elif spec == "empty":
        open(path, "w").close()
    elif spec == "large":
        with open(path, "wb") as handle:
            handle.write(b" " * 1000001)
    elif spec == "dir":
        path = os.path.join(folder, "d.csv")
        os.mkdir(path)
    elif spec == "missing":
        path = os.path.join(folder, "none.csv")
    elif spec == "not_csv":
        path = os.path.join(folder, "p.txt")
        with open(path, "w") as handle:
            handle.write(HEADER)
    elif spec == "blank":
        path = "   "
    elif spec == "not_text_path":
        path = None
    return portfolio, path, patch


# Path, setup, prices, skip, expected (code, count).
UPDATE = [
    (1, "none", {"A": 1}, False, ("NO_PORTFOLIO", 0)),
    (2, "held", {}, False, ("PRICES_INVALID", 0)),
    (3, "held", {"Z": 1}, True, ("OK", 0)),
    (4, "held", {"Z": 1}, False, ("NOT_HELD", 0)),
    (5, "held", {"CASH": 1}, False, ("CASH_PRICE_FIXED", 0)),
    (6, "held", {"A": 0}, False, ("PRICE_INVALID", 0)),
    (7, "held", {"A": 5}, False, ("OK", 1)),
    (8, "held", {"A": 5, " a": 6}, False, ("DUPLICATE_SYMBOL", 0)),
    (9, "held", {"A": 5, "B": 6}, False, ("OK", 2)),
]
# Path, text, expected code (None when the result is a list of prices).
PARSE = [
    (1, None, "CSV_NOT_TEXT"),
    (2, "", "CSV_EMPTY"),
    (3, "\n", "CSV_EMPTY"),
    (4, "a,b\n", "CSV_HEADER_INVALID"),
    (5, HEADER, "CSV_NO_PRICES"),
    (6, HEADER + "A," + "1" * 200000, "CSV_INVALID"),
    (7, HEADER + "\nA,1\n", "OK"),
    (8, HEADER + "A\n", "CSV_ROW_INVALID:2"),
    (9, HEADER + "A B,1\n", "SYMBOL_INVALID:2"),
    (10, HEADER + "A,1\nA,2\n", "DUPLICATE_SYMBOL:3"),
    (11, HEADER + "A,x\n", "PRICE_INVALID:2"),
    (12, HEADER + "A,0\n", "PRICE_INVALID:2"),
    (13, many_rows(1001), "TOO_MANY_ROWS"),
    (14, HEADER + "A,1\n", "OK"),
]
# Path, setup of the file, expected (code, count).
LOAD = [
    (1, "none", ("NO_PORTFOLIO", 0)),
    (2, "blank", ("PATH_INVALID", 0)),
    (3, "not_csv", ("NOT_CSV_FILE", 0)),
    (4, "missing", ("NO_FILE", 0)),
    (5, "dir", ("PATH_IS_DIRECTORY", 0)),
    (6, "empty", ("EMPTY_FILE", 0)),
    (7, "large", ("FILE_TOO_LARGE", 0)),
    (8, "not_text", ("NOT_TEXT", 0)),
    (9, "read_fails", ("READ_FAILED", 0)),
    (10, "bad_content", ("CSV_HEADER_INVALID", 0)),
    (11, "ok", ("OK", 1)),
]


def run_update(setup, prices, skip):
    """Run update_prices; return (result, lines)."""
    return trace(portfolio_module.update_prices,
                 (make_portfolio(setup), prices, skip))


def run_parse(text):
    """Run parse_prices_csv; return (code, lines)."""
    result, lines = trace(portfolio_module.parse_prices_csv, (text,))
    return result[0], lines


def run_load(spec, folder):
    """Run load_prices_csv; return (result, lines)."""
    portfolio, path, patch = prepare_file(spec, folder)
    return trace(
        portfolio_module.load_prices_csv, (portfolio, path), patch)


class TestSymbolicExecution(unittest.TestCase):
    """One case for each path in the symbolic trees."""

    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)

    def test_every_path_gives_the_expected_result(self):
        for path, setup, prices, skip, expected in UPDATE:
            with self.subTest(function="update_prices", path=path):
                self.assertEqual(expected, run_update(setup, prices, skip)[0])
        for path, text, expected in PARSE:
            with self.subTest(function="parse_prices_csv", path=path):
                self.assertEqual(expected, run_parse(text)[0])
        for path, spec, expected in LOAD:
            with self.subTest(function="load_prices_csv", path=path):
                folder = tempfile.mkdtemp(dir=self.folder)
                self.assertEqual(expected, run_load(spec, folder)[0])

    def test_path_4_covers_a_symbol_that_is_not_text_too(self):
        """The lookup fails in both cases and the same lines run."""
        not_held = run_update("held", {"Z": 1}, False)
        not_text = run_update("held", {5: 1}, False)
        self.assertEqual(("NOT_HELD", 0), not_held[0])
        self.assertEqual(("SYMBOL_NOT_TEXT", 0), not_text[0])
        self.assertEqual(not_held[1], not_text[1])

    def test_every_path_runs_a_different_series_of_lines(self):
        """The number of different traces is the number of paths."""
        update = {run_update(s, p, k)[1] for _, s, p, k, _ in UPDATE}
        parse = {run_parse(t)[1] for _, t, _ in PARSE}
        load = set()
        for _, spec, _ in LOAD:
            load.add(run_load(spec, tempfile.mkdtemp(dir=self.folder))[1])
        self.assertEqual((9, 14, 11), (len(UPDATE), len(PARSE), len(LOAD)))
        self.assertEqual((9, 14, 11), (len(update), len(parse), len(load)))

    def test_the_two_ok_paths_of_the_parser_give_the_same_prices(self):
        self.assertEqual(
            parse_prices(HEADER + "\nA,1\n"), parse_prices(HEADER + "A,1\n"))


def parse_prices(text):
    """Return the prices dict that the parser reads."""
    return portfolio_module.parse_prices_csv(text)[1]


if __name__ == "__main__":
    unittest.main()
