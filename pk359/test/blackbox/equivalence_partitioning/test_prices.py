"""Black-box testing, technique: equivalence partitioning.

Tool: unittest. Functions under test: update_prices, parse_prices_csv and
load_prices_csv (user story #14). Each input is split into classes. One
test uses one value from each class, and the class number (EP1, EP2, ...)
is in the test name.

update_prices (portfolio, prices, skip_unknown)
  EP1 no portfolio   EP2 prices not a dict   EP3 prices empty
  EP4 symbol not text   EP5 symbol not held   EP6 symbol not held and
  skip_unknown   EP7 symbol is cash   EP8 price not a number
  EP9 price zero or less   EP10 price not finite   EP11 same symbol twice
  (different case)   EP12 one valid price   EP13 several valid prices
  EP14 symbol in another case, with spaces   EP15 a price that replaces an
  older one

parse_prices_csv (text)
  EP16 not text   EP17 empty or blank   EP18 header wrong   EP19 header only
  EP20 row with the wrong number of cells   EP21 symbol not valid
  EP22 same symbol twice   EP23 price not written in digits   EP24 price zero
  EP25 valid rows   EP26 blank lines, capitals and spaces   EP27 a cell
  too large for the CSV reader

load_prices_csv (portfolio, path)
  EP28 no portfolio   EP29 path not text or blank   EP30 not a .csv file
  EP31 file does not exist   EP32 path is a folder   EP33 empty file
  EP34 file not UTF-8   EP35 file with an error in it   EP36 valid file
  EP37 valid file with a byte order mark   EP38 valid file with symbols the
  portfolio does not hold
"""

import os
import shutil
import tempfile
import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, load_prices_csv, parse_prices_csv, update_prices)


def make_portfolio():
    """Return a portfolio that holds VUSA, AAPL and some cash."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 10.0)
    portfolio.holdings["AAPL"] = Holding("AAPL", "stock", 2, 100.0)
    portfolio.holdings["CASH"] = Holding("CASH", "cash", 50, 1.0)
    return portfolio


class TestUpdatePrices(unittest.TestCase):
    def test_ep1_no_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", 0), update_prices(None, {"A": 1}))

    def test_ep2_prices_not_a_dict(self):
        for prices in (None, [("VUSA", 5)], "VUSA=5", 5):
            with self.subTest(prices=prices):
                self.assertEqual(
                    ("PRICES_INVALID", 0),
                    update_prices(make_portfolio(), prices))

    def test_ep3_prices_empty(self):
        self.assertEqual(
            ("PRICES_INVALID", 0), update_prices(make_portfolio(), {}))

    def test_ep4_symbol_not_text(self):
        self.assertEqual(
            ("SYMBOL_NOT_TEXT", 0), update_prices(make_portfolio(), {5: 1}))

    def test_ep5_symbol_not_held(self):
        portfolio = make_portfolio()
        self.assertEqual(
            ("NOT_HELD", 0), update_prices(portfolio, {"MSFT": 1}))
        self.assertEqual({}, portfolio.prices)

    def test_ep6_symbol_not_held_and_skipped(self):
        portfolio = make_portfolio()
        self.assertEqual(
            ("OK", 1),
            update_prices(portfolio, {"MSFT": 1, "VUSA": 12}, True))
        self.assertEqual({"VUSA": 12}, portfolio.prices)

    def test_ep7_symbol_is_cash(self):
        self.assertEqual(
            ("CASH_PRICE_FIXED", 0),
            update_prices(make_portfolio(), {"CASH": 1}))

    def test_ep8_price_not_a_number(self):
        for price in ("5", None, True, [5]):
            with self.subTest(price=price):
                self.assertEqual(
                    ("PRICE_INVALID", 0),
                    update_prices(make_portfolio(), {"VUSA": price}))

    def test_ep9_price_zero_or_less(self):
        for price in (0, -3, -0.5):
            with self.subTest(price=price):
                self.assertEqual(
                    ("PRICE_INVALID", 0),
                    update_prices(make_portfolio(), {"VUSA": price}))

    def test_ep10_price_not_finite(self):
        for price in (float("inf"), float("nan"), 10 ** 400):
            with self.subTest(price=price):
                self.assertEqual(
                    ("PRICE_INVALID", 0),
                    update_prices(make_portfolio(), {"VUSA": price}))

    def test_ep11_same_symbol_twice(self):
        portfolio = make_portfolio()
        self.assertEqual(
            ("DUPLICATE_SYMBOL", 0),
            update_prices(portfolio, {"VUSA": 1, "vusa": 2}))
        self.assertEqual({}, portfolio.prices)

    def test_ep12_one_valid_price(self):
        portfolio = make_portfolio()
        self.assertEqual(("OK", 1), update_prices(portfolio, {"VUSA": 12.5}))
        self.assertEqual({"VUSA": 12.5}, portfolio.prices)

    def test_ep13_several_valid_prices(self):
        portfolio = make_portfolio()
        self.assertEqual(
            ("OK", 2), update_prices(portfolio, {"VUSA": 12.5, "AAPL": 190}))
        self.assertEqual({"VUSA": 12.5, "AAPL": 190}, portfolio.prices)

    def test_ep14_symbol_in_another_case_with_spaces(self):
        portfolio = make_portfolio()
        update_prices(portfolio, {"  vusa ": 12.5})
        self.assertEqual({"VUSA": 12.5}, portfolio.prices)

    def test_ep15_a_new_price_replaces_an_old_one(self):
        portfolio = make_portfolio()
        update_prices(portfolio, {"VUSA": 12.5})
        update_prices(portfolio, {"VUSA": 13})
        self.assertEqual({"VUSA": 13}, portfolio.prices)

    def test_one_bad_price_changes_nothing(self):
        portfolio = make_portfolio()
        update_prices(portfolio, {"AAPL": 150})
        self.assertEqual(
            ("PRICE_INVALID", 0),
            update_prices(portfolio, {"VUSA": 12, "AAPL": -1}))
        self.assertEqual({"AAPL": 150}, portfolio.prices)


class TestParsePricesCsv(unittest.TestCase):
    def test_ep16_not_text(self):
        for text in (None, 5, b"symbol,price"):
            with self.subTest(text=text):
                self.assertEqual(
                    ("CSV_NOT_TEXT", {}), parse_prices_csv(text))

    def test_ep17_empty_or_blank(self):
        for text in ("", "\n\n", "  \n ,\n"):
            with self.subTest(text=text):
                self.assertEqual(("CSV_EMPTY", {}), parse_prices_csv(text))

    def test_ep18_header_wrong(self):
        for text in ("ticker,price\nA,1", "symbol;price\nA,1", "A,1"):
            with self.subTest(text=text):
                self.assertEqual(
                    ("CSV_HEADER_INVALID", {}), parse_prices_csv(text))

    def test_ep19_header_only(self):
        self.assertEqual(
            ("CSV_NO_PRICES", {}), parse_prices_csv("symbol,price\n"))

    def test_ep20_row_with_the_wrong_number_of_cells(self):
        self.assertEqual(
            ("CSV_ROW_INVALID:3", {}),
            parse_prices_csv("symbol,price\nA,1\nB,2,3"))

    def test_ep21_symbol_not_valid(self):
        self.assertEqual(
            ("SYMBOL_INVALID:2", {}), parse_prices_csv("symbol,price\nA B,1"))

    def test_ep22_same_symbol_twice(self):
        self.assertEqual(
            ("DUPLICATE_SYMBOL:3", {}),
            parse_prices_csv("symbol,price\nA,1\na,2"))

    def test_ep23_price_not_written_in_digits(self):
        self.assertEqual(
            ("PRICE_INVALID:2", {}), parse_prices_csv("symbol,price\nA,x"))

    def test_ep24_price_zero(self):
        self.assertEqual(
            ("PRICE_INVALID:2", {}), parse_prices_csv("symbol,price\nA,0"))

    def test_ep25_valid_rows(self):
        self.assertEqual(
            ("OK", {"A": 1.5, "BB": 20.0}),
            parse_prices_csv("symbol,price\nA,1.5\nBB,20\n"))

    def test_ep26_blank_lines_capitals_and_spaces(self):
        text = "\n  Symbol , PRICE \n\n a ,1.5\r\n\r\n b , 2 \n"
        self.assertEqual(
            ("OK", {"A": 1.5, "B": 2.0}), parse_prices_csv(text))

    def test_ep26_quoted_cells(self):
        self.assertEqual(
            ("OK", {"A": 1.5}),
            parse_prices_csv('"symbol","price"\n"A","1.5"\n'))

    def test_ep27_cell_too_large_for_the_csv_reader(self):
        text = "symbol,price\nA," + "9" * 200000
        self.assertEqual(("CSV_INVALID", {}), parse_prices_csv(text))


class TestLoadPricesCsv(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)
        self.portfolio = make_portfolio()

    def file(self, data, name="prices.csv"):
        """Write bytes to a file in the temporary folder."""
        path = os.path.join(self.folder, name)
        with open(path, "wb") as handle:
            handle.write(data)
        return path

    def test_ep28_no_portfolio(self):
        self.assertEqual(
            ("NO_PORTFOLIO", 0),
            load_prices_csv(None, self.file(b"symbol,price\nA,1")))

    def test_ep29_path_not_text_or_blank(self):
        for path in (None, 5, "", "   "):
            with self.subTest(path=path):
                self.assertEqual(
                    ("PATH_INVALID", 0),
                    load_prices_csv(self.portfolio, path))

    def test_ep30_not_a_csv_file(self):
        self.assertEqual(
            ("NOT_CSV_FILE", 0),
            load_prices_csv(self.portfolio, self.file(b"x", "prices.txt")))

    def test_ep31_file_does_not_exist(self):
        self.assertEqual(
            ("NO_FILE", 0),
            load_prices_csv(
                self.portfolio, os.path.join(self.folder, "none.csv")))

    def test_ep32_path_is_a_folder(self):
        path = os.path.join(self.folder, "folder.csv")
        os.mkdir(path)
        self.assertEqual(
            ("PATH_IS_DIRECTORY", 0), load_prices_csv(self.portfolio, path))

    def test_ep33_empty_file(self):
        self.assertEqual(
            ("EMPTY_FILE", 0),
            load_prices_csv(self.portfolio, self.file(b"")))

    def test_ep34_file_not_utf8(self):
        self.assertEqual(
            ("NOT_TEXT", 0),
            load_prices_csv(self.portfolio, self.file(b"symbol,price\n\xff")))

    def test_ep35_file_with_an_error_in_it(self):
        path = self.file(b"symbol,price\nVUSA,12\nAAPL,zero\n")
        self.assertEqual(
            ("PRICE_INVALID:3", 0), load_prices_csv(self.portfolio, path))
        self.assertEqual({}, self.portfolio.prices)

    def test_ep36_valid_file(self):
        path = self.file(b"symbol,price\nVUSA,12.5\nAAPL,190\n")
        self.assertEqual(("OK", 2), load_prices_csv(self.portfolio, path))
        self.assertEqual({"VUSA": 12.5, "AAPL": 190.0}, self.portfolio.prices)

    def test_ep37_valid_file_with_a_byte_order_mark(self):
        path = self.file(b"\xef\xbb\xbfsymbol,price\nVUSA,12.5\n")
        self.assertEqual(("OK", 1), load_prices_csv(self.portfolio, path))

    def test_ep38_symbols_the_portfolio_does_not_hold(self):
        path = self.file(b"symbol,price\nMSFT,400\nVUSA,12.5\nTSLA,200\n")
        self.assertEqual(("OK", 1), load_prices_csv(self.portfolio, path))
        self.assertEqual({"VUSA": 12.5}, self.portfolio.prices)

    def test_ep38_a_file_with_no_held_symbols_sets_nothing(self):
        path = self.file(b"symbol,price\nMSFT,400\n")
        self.assertEqual(("OK", 0), load_prices_csv(self.portfolio, path))
        self.assertEqual({}, self.portfolio.prices)

    def test_cash_in_the_file_is_an_error(self):
        path = self.file(b"symbol,price\nCASH,1\n")
        self.assertEqual(
            ("CASH_PRICE_FIXED", 0), load_prices_csv(self.portfolio, path))


if __name__ == "__main__":
    unittest.main()
