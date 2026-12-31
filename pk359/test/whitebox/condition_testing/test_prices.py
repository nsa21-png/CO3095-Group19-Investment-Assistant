"""White-box tests: condition testing.

Tool: unittest. Every single condition in the three functions is made true
and false, including each part of the combined decisions. The other
conditions are held at values that let the function reach the one being
tested. A part after "and" or "or" is only reached when the part before it
lets the function go on. The check was run with a small script that
instruments the source and records every outcome of every condition.

update_prices
  C1  portfolio is None                      C2  prices is not a dict
  C3  prices is empty                        C4  symbol is not held
  C5  skip_unknown is on                     C6  the lookup failed
  C7  the holding is cash                    C8  price is not finite
  C9  price is 0 or less                     C10 symbol is already in the
                                                 new prices
parse_prices_csv
  C11 text is not text                       C12 the row is blank
  C13 the header is not seen yet             C14 the header is wrong
  C15 the row has not 2 cells                C16 symbol does not fit
  C17 symbol seen already                    C18 price is not in digits
  C19 price is not above 0                   C20 1000 rows already
  C21 no header was seen                     C22 no prices were read
load_prices_csv
  C23 portfolio is None                      C24 path is not text
  C25 path is blank                          C26 path does not end in .csv
  C27 file does not exist                    C28 path is a folder
  C29 size is 0                              C30 size is above the limit
  C31 reading failed (not text, other)       C32 the CSV has an error
"""

import os
import shutil
import tempfile
import unittest
from unittest import mock

from investment_assistant.portfolio import (
    Holding, Portfolio, load_prices_csv, parse_prices_csv, update_prices)


def new_portfolio():
    """Return a portfolio that holds A (a stock) and some cash."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    portfolio.holdings["A"] = Holding("A", "stock", 2, 5.0)
    portfolio.holdings["CASH"] = Holding("CASH", "cash", 9, 1.0)
    return portfolio


def code(prices, skip=False):
    """Return the code of update_prices on a new portfolio."""
    return update_prices(new_portfolio(), prices, skip)[0]


class TestUpdatePrices(unittest.TestCase):
    def test_c1_true(self):
        self.assertEqual("NO_PORTFOLIO", update_prices(None, {"A": 1})[0])

    def test_c2_true(self):
        self.assertEqual("PRICES_INVALID", code([("A", 1)]))

    def test_c2_false_c3_true(self):
        self.assertEqual("PRICES_INVALID", code({}))

    def test_c3_false_c4_true_c5_false(self):
        self.assertEqual("NOT_HELD", code({"B": 1}))

    def test_c4_true_c5_true(self):
        self.assertEqual("OK", code({"B": 1}, True))

    def test_c4_false_c6_true(self):
        self.assertEqual("SYMBOL_NOT_TEXT", code({1: 1}))

    def test_c6_false_c7_true(self):
        self.assertEqual("CASH_PRICE_FIXED", code({"CASH": 1}))

    def test_c7_false_c8_true(self):
        self.assertEqual("PRICE_INVALID", code({"A": "1"}))

    def test_c8_false_c9_true(self):
        self.assertEqual("PRICE_INVALID", code({"A": 0}))

    def test_c9_false_c10_false(self):
        self.assertEqual("OK", code({"A": 1}))

    def test_c10_true(self):
        self.assertEqual("DUPLICATE_SYMBOL", code({"A": 1, " a": 2}))


class TestParsePricesCsv(unittest.TestCase):
    def parse(self, text):
        """Return the code that parse_prices_csv gives."""
        return parse_prices_csv(text)[0]

    def test_c11_true(self):
        self.assertEqual("CSV_NOT_TEXT", self.parse(5))

    def test_c12_true_and_c21_true(self):
        self.assertEqual("CSV_EMPTY", self.parse(" \n"))

    def test_c12_false_c13_true_c14_true(self):
        self.assertEqual("CSV_HEADER_INVALID", self.parse("a,b"))

    def test_c14_false_c13_false_c15_true(self):
        self.assertEqual("CSV_ROW_INVALID:2", self.parse("symbol,price\nA"))

    def test_c15_false_c16_true(self):
        self.assertEqual(
            "SYMBOL_INVALID:2", self.parse("symbol,price\nA B,1"))

    def test_c16_false_c17_true(self):
        self.assertEqual(
            "DUPLICATE_SYMBOL:3", self.parse("symbol,price\nA,1\nA,2"))

    def test_c17_false_c18_true(self):
        self.assertEqual("PRICE_INVALID:2", self.parse("symbol,price\nA,x"))

    def test_c18_false_c19_true(self):
        self.assertEqual("PRICE_INVALID:2", self.parse("symbol,price\nA,0"))

    def test_c19_false_c20_true(self):
        text = "symbol,price\n" + "\n".join(
            "S%d,1" % i for i in range(1001))
        self.assertEqual("TOO_MANY_ROWS", self.parse(text))

    def test_c20_false_c21_false_c22_false(self):
        self.assertEqual("OK", self.parse("symbol,price\nA,1"))

    def test_c22_true(self):
        self.assertEqual("CSV_NO_PRICES", self.parse("symbol,price"))


class TestLoadPricesCsv(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)

    def file(self, data, name="p.csv"):
        path = os.path.join(self.folder, name)
        with open(path, "wb") as handle:
            handle.write(data)
        return path

    def load(self, path):
        """Return the code that load_prices_csv gives."""
        return load_prices_csv(new_portfolio(), path)[0]

    def test_c23_true(self):
        self.assertEqual(
            "NO_PORTFOLIO", load_prices_csv(None, self.file(b"x"))[0])

    def test_c24_true(self):
        self.assertEqual("PATH_INVALID", self.load(None))

    def test_c24_false_c25_true(self):
        self.assertEqual("PATH_INVALID", self.load("  "))

    def test_c25_false_c26_true(self):
        self.assertEqual(
            "NOT_CSV_FILE", self.load(self.file(b"x", "p.txt")))

    def test_c26_false_c27_true(self):
        self.assertEqual(
            "NO_FILE", self.load(os.path.join(self.folder, "no.csv")))

    def test_c27_false_c28_true(self):
        os.mkdir(os.path.join(self.folder, "d.csv"))
        self.assertEqual(
            "PATH_IS_DIRECTORY",
            self.load(os.path.join(self.folder, "d.csv")))

    def test_c28_false_c29_true(self):
        self.assertEqual("EMPTY_FILE", self.load(self.file(b"")))

    def test_c29_false_c30_true(self):
        self.assertEqual(
            "FILE_TOO_LARGE", self.load(self.file(b"x" * 1000001)))

    def test_c30_false_c31_true(self):
        self.assertEqual("NOT_TEXT", self.load(self.file(b"\xff")))

    def test_c31_true_for_another_read_error(self):
        path = self.file(b"symbol,price\nA,1")
        with mock.patch("builtins.open", side_effect=PermissionError):
            self.assertEqual("READ_FAILED", self.load(path))

    def test_c31_false_c32_true(self):
        self.assertEqual(
            "CSV_HEADER_INVALID", self.load(self.file(b"a,b")))

    def test_c32_false(self):
        self.assertEqual(
            "OK", self.load(self.file(b"symbol,price\nA,1")))


if __name__ == "__main__":
    unittest.main()
