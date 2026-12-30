"""White-box tests: branch coverage.

Tool: unittest, with coverage.py (--branch) to measure. Functions under
test: update_prices, parse_prices_csv and load_prices_csv (user story #14).
Every decision is made true and false at least once, so every branch is
taken. Each case below is one test.

update_prices
  D1  portfolio is None                      T: A1     F: A2
  D2  prices not a dict or empty             T: A2     F: A3
  D3  (loop) there is another price          T: A3     F: A8
  D4  not held and skipped                   T: A3     F: A4
  D5  the lookup failed                      T: A4     F: A5
  D6  the holding is cash                    T: A5     F: A6
  D7  the price is not valid                 T: A6     F: A7
  D8  the symbol is already in the new set   T: A7     F: A8
parse_prices_csv
  D9  text is not text                       T: B1     F: B2
  D10 (loop) there is another row            T: B2     F: B12
  D11 the row is blank                       T: B11    F: B2
  D12 the header is not seen yet             T: B2     F: B5
  D13 the header is wrong                    T: B2     F: B12
  D14 the row has not 2 cells                T: B3     F: B4
  D15 the symbol does not fit                T: B4     F: B5
  D16 the symbol was seen                    T: B5     F: B6
  D17 the price is not in digits             T: B6     F: B7
  D18 the price is not above 0               T: B7     F: B8
  D19 1000 rows already                      T: B8     F: B12
  D20 the CSV reader fails                   T: B9     F: B12
  D21 no header was seen                     T: B10    F: B12
  D22 no prices were read                    T: B13    F: B12
load_prices_csv
  D23 portfolio is None                      T: C1     F: C2
  D24 path is not text or blank              T: C2     F: C3
  D25 path does not end in .csv              T: C3     F: C4
  D26 file does not exist                    T: C4     F: C5
  D27 path is a folder                       T: C5     F: C6
  D28 size is 0                              T: C6     F: C7
  D29 size is above the limit                T: C7     F: C8
  D30 the read works                         F: C8, C9 T: C12
  D31 the CSV has an error                   T: C10    F: C11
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


class TestUpdatePrices(unittest.TestCase):
    def test_a1_no_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", 0), update_prices(None, {"A": 1}))

    def test_a2_prices_empty(self):
        self.assertEqual(
            ("PRICES_INVALID", 0), update_prices(new_portfolio(), {}))

    def test_a3_not_held_and_skipped(self):
        self.assertEqual(
            ("OK", 0), update_prices(new_portfolio(), {"Z": 1}, True))

    def test_a4_lookup_failed(self):
        self.assertEqual(
            ("NOT_HELD", 0), update_prices(new_portfolio(), {"Z": 1}))

    def test_a5_cash(self):
        self.assertEqual(
            ("CASH_PRICE_FIXED", 0),
            update_prices(new_portfolio(), {"CASH": 1}))

    def test_a6_price_not_valid(self):
        self.assertEqual(
            ("PRICE_INVALID", 0), update_prices(new_portfolio(), {"A": -1}))

    def test_a7_same_symbol_twice(self):
        self.assertEqual(
            ("DUPLICATE_SYMBOL", 0),
            update_prices(new_portfolio(), {"A": 1, "a": 1}))

    def test_a8_prices_are_kept(self):
        portfolio = new_portfolio()
        self.assertEqual(("OK", 1), update_prices(portfolio, {"A": 3}))
        self.assertEqual({"A": 3}, portfolio.prices)


class TestParsePricesCsv(unittest.TestCase):
    def test_b1_not_text(self):
        self.assertEqual(("CSV_NOT_TEXT", {}), parse_prices_csv(b""))

    def test_b2_header_wrong(self):
        self.assertEqual(
            ("CSV_HEADER_INVALID", {}), parse_prices_csv("a,b\nA,1"))

    def test_b3_row_with_one_cell(self):
        self.assertEqual(
            ("CSV_ROW_INVALID:2", {}), parse_prices_csv("symbol,price\nA"))

    def test_b4_symbol_not_valid(self):
        self.assertEqual(
            ("SYMBOL_INVALID:2", {}),
            parse_prices_csv("symbol,price\n!,1"))

    def test_b5_same_symbol_twice(self):
        self.assertEqual(
            ("DUPLICATE_SYMBOL:3", {}),
            parse_prices_csv("symbol,price\nA,1\nA,1"))

    def test_b6_price_not_in_digits(self):
        self.assertEqual(
            ("PRICE_INVALID:2", {}), parse_prices_csv("symbol,price\nA,.5"))

    def test_b7_price_zero(self):
        self.assertEqual(
            ("PRICE_INVALID:2", {}), parse_prices_csv("symbol,price\nA,0.0"))

    def test_b8_too_many_rows(self):
        text = "symbol,price\n" + "\n".join(
            "S%d,1" % i for i in range(1001))
        self.assertEqual(("TOO_MANY_ROWS", {}), parse_prices_csv(text))

    def test_b9_csv_reader_fails(self):
        self.assertEqual(
            ("CSV_INVALID", {}),
            parse_prices_csv("symbol,price\nA," + "1" * 200000))

    def test_b10_nothing_but_blank_rows(self):
        self.assertEqual(("CSV_EMPTY", {}), parse_prices_csv("\n,\n"))

    def test_b11_blank_row_between_rows(self):
        self.assertEqual(
            ("OK", {"A": 1.0, "B": 2.0}),
            parse_prices_csv("symbol,price\nA,1\n\nB,2"))

    def test_b12_valid(self):
        self.assertEqual(
            ("OK", {"A": 1.0}), parse_prices_csv("symbol,price\nA,1"))

    def test_b13_header_only(self):
        self.assertEqual(
            ("CSV_NO_PRICES", {}), parse_prices_csv("symbol,price"))


class TestLoadPricesCsv(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)

    def file(self, data, name="p.csv"):
        path = os.path.join(self.folder, name)
        with open(path, "wb") as handle:
            handle.write(data)
        return path

    def test_c1_no_portfolio(self):
        self.assertEqual(
            ("NO_PORTFOLIO", 0), load_prices_csv(None, self.file(b"x")))

    def test_c2_path_blank(self):
        self.assertEqual(
            ("PATH_INVALID", 0), load_prices_csv(new_portfolio(), ""))

    def test_c3_not_csv(self):
        self.assertEqual(
            ("NOT_CSV_FILE", 0),
            load_prices_csv(new_portfolio(), self.file(b"x", "p.json")))

    def test_c4_missing(self):
        self.assertEqual(
            ("NO_FILE", 0),
            load_prices_csv(
                new_portfolio(), os.path.join(self.folder, "n.csv")))

    def test_c5_directory(self):
        os.mkdir(os.path.join(self.folder, "d.csv"))
        self.assertEqual(
            ("PATH_IS_DIRECTORY", 0),
            load_prices_csv(
                new_portfolio(), os.path.join(self.folder, "d.csv")))

    def test_c6_empty(self):
        self.assertEqual(
            ("EMPTY_FILE", 0),
            load_prices_csv(new_portfolio(), self.file(b"")))

    def test_c7_too_large(self):
        self.assertEqual(
            ("FILE_TOO_LARGE", 0),
            load_prices_csv(new_portfolio(), self.file(b" " * 1000001)))

    def test_c8_not_text(self):
        self.assertEqual(
            ("NOT_TEXT", 0),
            load_prices_csv(new_portfolio(), self.file(b"\x80")))

    def test_c9_other_read_error(self):
        path = self.file(b"symbol,price\nA,1")
        with mock.patch("builtins.open", side_effect=OSError):
            self.assertEqual(
                ("READ_FAILED", 0), load_prices_csv(new_portfolio(), path))

    def test_c10_error_in_the_csv(self):
        self.assertEqual(
            ("CSV_NO_PRICES", 0),
            load_prices_csv(new_portfolio(), self.file(b"symbol,price\n")))

    def test_c11_valid(self):
        portfolio = new_portfolio()
        path = self.file(b"symbol,price\nA,2")
        self.assertEqual(("OK", 1), load_prices_csv(portfolio, path))
        self.assertEqual({"A": 2.0}, portfolio.prices)

    def test_c12_read_works_for_a_file_with_a_bom(self):
        portfolio = new_portfolio()
        path = self.file(b"\xef\xbb\xbfsymbol,price\nA,2")
        self.assertEqual(("OK", 1), load_prices_csv(portfolio, path))


if __name__ == "__main__":
    unittest.main()
