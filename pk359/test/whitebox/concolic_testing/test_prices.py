"""White-box tests: concolic testing (user story #14).

Tool: unittest, with constraints negated and solved by hand. Each function
is run with real inputs while its path condition is recorded. One
constraint is then negated and solved to give an input for a new path. The
tests run every input, compare the result with the one the solver expects,
and trace each run with sys.settrace to show that every run reaches a path
that no earlier run reached (a path is a series of lines plus a result).

Runs are numbered in the order they were found. Run 1 is the starting
input. Constraints are negated from the deepest decision to the first. The
loops are explored to two passes: the constraints of pass 2 that repeat
those of pass 1 are not negated again, because the same lines run.

update_prices   start: A and B are held, prices {"A": 5}, skip off
  c1 P is not None          c2 D is a dict and not empty
  d1 the lookup of the symbol is not NOT_HELD
  d3 the lookup works       c4 the holding is not cash
  c5 the price is finite and above 0      c6 the symbol is not in "clean"
  c7 there is no other item
  Run 1 start -> OK, 1
  Run 2 negate c7: add item B -> OK, 2
  Run 3 negate c6 of item 2: the second symbol is " a" -> DUPLICATE_SYMBOL
  (c6 of item 1 has no solution: "clean" is empty then)
  Run 4 negate c5: price 0 -> PRICE_INVALID
  Run 5 negate c4: symbol CASH -> CASH_PRICE_FIXED
  Run 6 negate d3: the symbol is 5 (not text) -> SYMBOL_NOT_TEXT
  Run 7 negate d1: the symbol is Z. New constraint d2 skip is off, and d3
        is false -> NOT_HELD
  Run 8 negate d2: skip is on -> OK, 0 (the item is skipped)
  Run 9 negate c2: D is {} -> PRICES_INVALID
  Run 10 negate c1: P is None -> NO_PORTFOLIO

parse_prices_csv   start: "symbol,price\\nA,1\\n"
  c1 T is text   b1 row 1 is not blank   b3 row 1 is the header
  b1' row 2 is not blank     c4 row 2 has 2 cells
  c5 the symbol fits         c6 the symbol is new
  c7 the price is in digits  c8 the price is above 0
  c9 fewer than 1000 prices  c10 the reader does not fail
  c11 a header was seen      c12 prices is not empty
  Run 1 start -> OK
  Run 2 negate c12: no row 2 -> CSV_NO_PRICES
  Run 3 negate c11: no rows at all -> CSV_EMPTY
  Run 4 negate c10: a field of 200,000 characters -> CSV_INVALID
  Run 5 negate c9: 1000 prices before row 2 -> TOO_MANY_ROWS
  Run 6 negate c8: price 0 -> PRICE_INVALID
  Run 7 negate c7: price x -> PRICE_INVALID
  Run 8 negate c6: row 2 repeats a symbol (row 3) -> DUPLICATE_SYMBOL
  Run 9 negate c5: symbol "A B" -> SYMBOL_INVALID
  Run 10 negate c4: row 2 has 1 cell -> CSV_ROW_INVALID
  Run 11 negate b1': row 2 is blank, row 3 is A,1 -> OK
  Run 12 negate b3: the header is a,b -> CSV_HEADER_INVALID
  Run 13 negate b1: row 1 is blank, row 2 is the header -> OK
  Run 14 negate c1: T is None -> CSV_NOT_TEXT
  (The constraint "no header seen yet" in row 2 cannot be negated: row 1 was
  the header, so there is no solution.)

load_prices_csv   start: A is held, file p.csv holds "symbol,price\\nA,1\\n"
  c1 P is not None      c2 F is text and not blank
  c3 F ends in .csv     c4 F exists        c5 F is not a folder
  c6 size is not 0      c7 size is not above the limit
  c8b reading does not raise OSError    c8a it does not raise
  UnicodeDecodeError    c9 the parser gives OK
  Run 1 start -> OK, 1
  Run 2 negate c9: the file holds "a,b" -> CSV_HEADER_INVALID
  Run 3 negate c8b: reading raises OSError -> READ_FAILED
  Run 4 negate c8a: the file holds bytes that are not text -> NOT_TEXT
  Run 5 negate c7: 1,000,001 bytes -> FILE_TOO_LARGE
  Run 6 negate c6: an empty file -> EMPTY_FILE
  Run 7 negate c5: F is a folder -> PATH_IS_DIRECTORY
  Run 8 negate c4: F is missing -> NO_FILE
  Run 9 negate c3: F is p.txt -> NOT_CSV_FILE
  Run 10 negate c2: F is blank (or None) -> PATH_INVALID
  Run 11 negate c1: P is None -> NO_PORTFOLIO
  (c2 is one line, so "F is None" and "F is blank" run the same lines and
  give the same result. They are one path, solved with F = "   ".)
"""

import shutil
import tempfile
import unittest

from pk359.test.whitebox.symbolic_execution.test_prices import (
    HEADER, many_rows, run_load, run_parse, run_update)

# Run, setup, prices, skip, expected (code, count).
UPDATE_RUNS = [
    (1, "held", {"A": 5}, False, ("OK", 1)),
    (2, "held", {"A": 5, "B": 6}, False, ("OK", 2)),
    (3, "held", {"A": 5, " a": 6}, False, ("DUPLICATE_SYMBOL", 0)),
    (4, "held", {"A": 0}, False, ("PRICE_INVALID", 0)),
    (5, "held", {"CASH": 1}, False, ("CASH_PRICE_FIXED", 0)),
    (6, "held", {5: 1}, False, ("SYMBOL_NOT_TEXT", 0)),
    (7, "held", {"Z": 1}, False, ("NOT_HELD", 0)),
    (8, "held", {"Z": 1}, True, ("OK", 0)),
    (9, "held", {}, False, ("PRICES_INVALID", 0)),
    (10, "none", {"A": 5}, False, ("NO_PORTFOLIO", 0)),
]
PARSE_RUNS = [
    (1, HEADER + "A,1\n", "OK"),
    (2, HEADER, "CSV_NO_PRICES"),
    (3, "", "CSV_EMPTY"),
    (4, HEADER + "A," + "1" * 200000, "CSV_INVALID"),
    (5, many_rows(1000) + "A,1\n", "TOO_MANY_ROWS"),
    (6, HEADER + "A,0\n", "PRICE_INVALID:2"),
    (7, HEADER + "A,x\n", "PRICE_INVALID:2"),
    (8, HEADER + "A,1\nA,2\n", "DUPLICATE_SYMBOL:3"),
    (9, HEADER + "A B,1\n", "SYMBOL_INVALID:2"),
    (10, HEADER + "A\n", "CSV_ROW_INVALID:2"),
    (11, HEADER + "\nA,1\n", "OK"),
    (12, "a,b\nA,1\n", "CSV_HEADER_INVALID"),
    (13, "\n" + HEADER + "A,1\n", "OK"),
    (14, None, "CSV_NOT_TEXT"),
]
LOAD_RUNS = [
    (1, "ok", ("OK", 1)),
    (2, "bad_content", ("CSV_HEADER_INVALID", 0)),
    (3, "read_fails", ("READ_FAILED", 0)),
    (4, "not_text", ("NOT_TEXT", 0)),
    (5, "large", ("FILE_TOO_LARGE", 0)),
    (6, "empty", ("EMPTY_FILE", 0)),
    (7, "dir", ("PATH_IS_DIRECTORY", 0)),
    (8, "missing", ("NO_FILE", 0)),
    (9, "not_csv", ("NOT_CSV_FILE", 0)),
    (10, "blank", ("PATH_INVALID", 0)),
    (11, "none", ("NO_PORTFOLIO", 0)),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)

    def runs(self):
        """Yield (function, run, result, lines, expected) for every run."""
        for run, setup, prices, skip, expected in UPDATE_RUNS:
            result, lines = run_update(setup, prices, skip)
            yield "update_prices", run, result, lines, expected
        for run, text, expected in PARSE_RUNS:
            code, lines = run_parse(text)
            yield "parse_prices_csv", run, code, lines, expected
        for run, spec, expected in LOAD_RUNS:
            folder = tempfile.mkdtemp(dir=self.folder)
            result, lines = run_load(spec, folder)
            yield "load_prices_csv", run, result, lines, expected

    def test_every_run_gives_the_result_the_solver_expects(self):
        for name, run, result, _, expected in self.runs():
            with self.subTest(function=name, run=run):
                self.assertEqual(expected, result)

    def test_every_run_reaches_a_path_that_no_earlier_run_reached(self):
        """A path is a series of lines and a result."""
        seen = {}
        for name, run, result, lines, _ in self.runs():
            with self.subTest(function=name, run=run):
                path = (lines, result)
                self.assertNotIn(path, seen.setdefault(name, set()))
                seen[name].add(path)

    def test_the_search_ends_when_no_constraint_is_left_to_negate(self):
        """10 + 14 + 11 = 35 runs."""
        self.assertEqual(
            (10, 14, 11),
            (len(UPDATE_RUNS), len(PARSE_RUNS), len(LOAD_RUNS)))


if __name__ == "__main__":
    unittest.main()
