"""White-box testing, technique: statement coverage.

Tool: unittest, with coverage.py to measure. Functions under test:
update_prices, parse_prices_csv and load_prices_csv (user story #14). There
is one test for each return statement and for each other statement that the
return tests do not reach (the statements that set the prices, the loop that
reads the rows), so every statement of the three functions runs at least
once.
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


class UpdatePricesStatements(unittest.TestCase):
    def test_no_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", 0), update_prices(None, {"A": 1}))

    def test_prices_not_a_dict(self):
        self.assertEqual(
            ("PRICES_INVALID", 0), update_prices(new_portfolio(), []))

    def test_symbol_not_held(self):
        self.assertEqual(
            ("NOT_HELD", 0), update_prices(new_portfolio(), {"B": 1}))

    def test_not_held_but_skipped(self):
        self.assertEqual(
            ("OK", 0), update_prices(new_portfolio(), {"B": 1}, True))

    def test_cash(self):
        self.assertEqual(
            ("CASH_PRICE_FIXED", 0),
            update_prices(new_portfolio(), {"CASH": 1}))

    def test_price_not_valid(self):
        self.assertEqual(
            ("PRICE_INVALID", 0), update_prices(new_portfolio(), {"A": 0}))

    def test_same_symbol_twice(self):
        self.assertEqual(
            ("DUPLICATE_SYMBOL", 0),
            update_prices(new_portfolio(), {"A": 1, "a": 2}))

    def test_valid_prices_are_set(self):
        portfolio = new_portfolio()
        self.assertEqual(("OK", 1), update_prices(portfolio, {"A": 6.5}))
        self.assertEqual({"A": 6.5}, portfolio.prices)


class ParsePricesCsvStatements(unittest.TestCase):
    def test_not_text(self):
        self.assertEqual(("CSV_NOT_TEXT", {}), parse_prices_csv(None))

    def test_header_wrong(self):
        self.assertEqual(
            ("CSV_HEADER_INVALID", {}), parse_prices_csv("a,b\n"))

    def test_row_with_the_wrong_number_of_cells(self):
        self.assertEqual(
            ("CSV_ROW_INVALID:2", {}),
            parse_prices_csv("symbol,price\nA\n"))

    def test_symbol_not_valid(self):
        self.assertEqual(
            ("SYMBOL_INVALID:2", {}),
            parse_prices_csv("symbol,price\nA B,1\n"))

    def test_same_symbol_twice(self):
        self.assertEqual(
            ("DUPLICATE_SYMBOL:3", {}),
            parse_prices_csv("symbol,price\nA,1\nA,2\n"))

    def test_price_not_in_digits(self):
        self.assertEqual(
            ("PRICE_INVALID:2", {}),
            parse_prices_csv("symbol,price\nA,x\n"))

    def test_price_zero(self):
        self.assertEqual(
            ("PRICE_INVALID:2", {}),
            parse_prices_csv("symbol,price\nA,0\n"))

    def test_too_many_rows(self):
        text = "symbol,price\n" + "\n".join(
            "S%d,1" % i for i in range(1001))
        self.assertEqual(("TOO_MANY_ROWS", {}), parse_prices_csv(text))

    def test_csv_reader_error(self):
        self.assertEqual(
            ("CSV_INVALID", {}),
            parse_prices_csv("symbol,price\nA," + "1" * 200000))

    def test_nothing_in_the_text(self):
        self.assertEqual(("CSV_EMPTY", {}), parse_prices_csv("\n \n"))

    def test_header_only(self):
        self.assertEqual(
            ("CSV_NO_PRICES", {}), parse_prices_csv("symbol,price\n"))

    def test_valid_rows_and_a_blank_line(self):
        self.assertEqual(
            ("OK", {"A": 1.0, "B": 2.5}),
            parse_prices_csv("symbol,price\nA,1\n\nb,2.5\n"))


class LoadPricesCsvStatements(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)

    def file(self, data, name="p.csv"):
        path = os.path.join(self.folder, name)
        with open(path, "wb") as handle:
            handle.write(data)
        return path

    def test_no_portfolio(self):
        self.assertEqual(
            ("NO_PORTFOLIO", 0), load_prices_csv(None, self.file(b"x")))

    def test_path_blank(self):
        self.assertEqual(
            ("PATH_INVALID", 0), load_prices_csv(new_portfolio(), " "))

    def test_not_a_csv_file(self):
        self.assertEqual(
            ("NOT_CSV_FILE", 0),
            load_prices_csv(new_portfolio(), self.file(b"x", "p.txt")))

    def test_no_file(self):
        self.assertEqual(
            ("NO_FILE", 0),
            load_prices_csv(
                new_portfolio(), os.path.join(self.folder, "none.csv")))

    def test_directory(self):
        os.mkdir(os.path.join(self.folder, "d.csv"))
        self.assertEqual(
            ("PATH_IS_DIRECTORY", 0),
            load_prices_csv(
                new_portfolio(), os.path.join(self.folder, "d.csv")))

    def test_empty_file(self):
        self.assertEqual(
            ("EMPTY_FILE", 0),
            load_prices_csv(new_portfolio(), self.file(b"")))

    def test_file_too_large(self):
        self.assertEqual(
            ("FILE_TOO_LARGE", 0),
            load_prices_csv(new_portfolio(), self.file(b"x" * 1000001)))

    def test_not_text(self):
        self.assertEqual(
            ("NOT_TEXT", 0),
            load_prices_csv(new_portfolio(), self.file(b"\xff\xfe\x00")))

    def test_read_fails(self):
        path = self.file(b"symbol,price\nA,1\n")
        with mock.patch("builtins.open", side_effect=OSError):
            self.assertEqual(
                ("READ_FAILED", 0), load_prices_csv(new_portfolio(), path))

    def test_error_in_the_file(self):
        self.assertEqual(
            ("PRICE_INVALID:2", 0),
            load_prices_csv(
                new_portfolio(), self.file(b"symbol,price\nA,no\n")))

    def test_valid_file(self):
        portfolio = new_portfolio()
        path = self.file(b"symbol,price\nA,6.5\nB,1\n")
        self.assertEqual(("OK", 1), load_prices_csv(portfolio, path))
        self.assertEqual({"A": 6.5}, portfolio.prices)


if __name__ == "__main__":
    unittest.main()
