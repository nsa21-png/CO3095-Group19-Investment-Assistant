"""Black-box testing, technique: boundary value analysis.

Tool: unittest. Functions under test: update_prices, parse_prices_csv and
load_prices_csv (user story #14). Boundaries from the specification: a
price above 0 and finite, a price written with digits and at most one
decimal point, a symbol of 1 to 12 characters, at most 1,000 price rows,
a file of at most 1,000,000 bytes, and a file that is not empty.
"""

import os
import shutil
import tempfile
import unittest

from investment_assistant.portfolio import (
    MAX_FILE_BYTES, MAX_PRICE_ROWS, Holding, Portfolio, load_prices_csv,
    parse_prices_csv, update_prices)


def held(*symbols):
    """Return a portfolio that holds the symbols as stocks."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol in symbols:
        portfolio.holdings[symbol] = Holding(symbol, "stock", 1, 1.0)
    return portfolio


def parse(*rows):
    """Parse a CSV text made of the header and the rows."""
    return parse_prices_csv("\n".join(("symbol,price",) + rows))


class UpdatePricesBoundaries(unittest.TestCase):
    """The edge between a usable price and one that is not."""

    def code(self, price):
        return update_prices(held("A"), {"A": price})[0]

    def test_zero_is_rejected(self):
        self.assertEqual("PRICE_INVALID", self.code(0))

    def test_smallest_positive_price_is_accepted(self):
        self.assertEqual("OK", self.code(5e-324))

    def test_negative_price_is_rejected(self):
        self.assertEqual("PRICE_INVALID", self.code(-0.01))

    def test_largest_float_is_accepted_and_infinity_is_not(self):
        self.assertEqual("OK", self.code(1.7976931348623157e308))
        self.assertEqual("PRICE_INVALID", self.code(float("inf")))

    def test_whole_number_too_big_for_a_float_is_rejected(self):
        self.assertEqual("PRICE_INVALID", self.code(10 ** 400))

    def test_one_price_and_an_empty_dict(self):
        self.assertEqual(("OK", 1), update_prices(held("A"), {"A": 1}))
        self.assertEqual(
            ("PRICES_INVALID", 0), update_prices(held("A"), {}))

    def test_the_last_price_decides_whether_any_is_set(self):
        portfolio = held("A", "B")
        self.assertEqual(
            ("PRICE_INVALID", 0),
            update_prices(portfolio, {"A": 1, "B": 0}))
        self.assertEqual({}, portfolio.prices)


class CsvPriceBoundaries(unittest.TestCase):
    """The text of a price."""

    def test_zero_is_rejected(self):
        self.assertEqual(("PRICE_INVALID:2", {}), parse("A,0"))
        self.assertEqual(("PRICE_INVALID:2", {}), parse("A,0.00"))

    def test_smallest_written_price_is_accepted(self):
        self.assertEqual(("OK", {"A": 0.0001}), parse("A,0.0001"))

    def test_a_decimal_point_needs_digits_on_both_sides(self):
        for text in (".5", "5.", ".", "5.5.5"):
            with self.subTest(text=text):
                self.assertEqual(
                    ("PRICE_INVALID:2", {}), parse("A," + text))

    def test_leading_zeros_are_accepted(self):
        self.assertEqual(("OK", {"A": 0.5}), parse("A,00.5"))

    def test_signs_exponents_and_commas_are_rejected(self):
        for text in ("-1", "+1", "1e3", "1_000", "nan", "inf", "£5"):
            with self.subTest(text=text):
                self.assertEqual(
                    ("PRICE_INVALID:2", {}), parse("A," + text))

    def test_the_largest_float_written_in_digits(self):
        code, prices = parse("A,1" + "0" * 308)
        self.assertEqual(("OK", 1e308), (code, prices["A"]))

    def test_one_digit_more_is_too_big_for_a_float(self):
        self.assertEqual(
            ("PRICE_INVALID:2", {}), parse("A,1" + "0" * 309))


class CsvSymbolBoundaries(unittest.TestCase):
    """Symbol length."""

    def test_one_character_is_accepted(self):
        self.assertEqual(("OK", {"A": 1.0}), parse("A,1"))

    def test_twelve_characters_are_accepted(self):
        self.assertEqual(("OK", {"A" * 12: 1.0}), parse("a" * 12 + ",1"))

    def test_thirteen_characters_are_rejected(self):
        self.assertEqual(("SYMBOL_INVALID:2", {}), parse("A" * 13 + ",1"))

    def test_an_empty_symbol_is_rejected(self):
        self.assertEqual(("SYMBOL_INVALID:2", {}), parse(",1"))


class CsvRowBoundaries(unittest.TestCase):
    """The number of rows."""

    def rows(self, count):
        return ["S%d,1" % i for i in range(count)]

    def test_no_rows_after_the_header(self):
        self.assertEqual(("CSV_NO_PRICES", {}), parse())

    def test_one_row(self):
        self.assertEqual(1, len(parse(*self.rows(1))[1]))

    def test_the_largest_number_of_rows_is_accepted(self):
        code, prices = parse(*self.rows(MAX_PRICE_ROWS))
        self.assertEqual(("OK", MAX_PRICE_ROWS), (code, len(prices)))

    def test_one_row_more_is_rejected(self):
        self.assertEqual(
            ("TOO_MANY_ROWS", {}), parse(*self.rows(MAX_PRICE_ROWS + 1)))

    def test_a_row_with_one_or_three_cells_is_rejected(self):
        self.assertEqual(("CSV_ROW_INVALID:2", {}), parse("A"))
        self.assertEqual(("CSV_ROW_INVALID:2", {}), parse("A,1,2"))

    def test_the_header_needs_exactly_two_cells(self):
        self.assertEqual(
            ("CSV_HEADER_INVALID", {}), parse_prices_csv("symbol\nA,1"))
        self.assertEqual(
            ("CSV_HEADER_INVALID", {}),
            parse_prices_csv("symbol,price,x\nA,1"))


class FileSizeBoundaries(unittest.TestCase):
    """The size of the file."""

    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)
        self.path = os.path.join(self.folder, "prices.csv")

    def write(self, data):
        with open(self.path, "wb") as handle:
            handle.write(data)

    def test_an_empty_file_is_rejected(self):
        self.write(b"")
        self.assertEqual(
            ("EMPTY_FILE", 0), load_prices_csv(held("A"), self.path))

    def test_a_one_byte_file_has_no_header(self):
        self.write(b"x")
        self.assertEqual(
            ("CSV_HEADER_INVALID", 0), load_prices_csv(held("A"), self.path))

    def test_a_file_of_the_largest_size_is_accepted(self):
        body = b"symbol,price\nA,2.5\n"
        self.write(body + b"\n" * (MAX_FILE_BYTES - len(body)))
        self.assertEqual(os.path.getsize(self.path), MAX_FILE_BYTES)
        self.assertEqual(("OK", 1), load_prices_csv(held("A"), self.path))

    def test_one_byte_more_is_rejected(self):
        body = b"symbol,price\nA,2.5\n"
        self.write(body + b"\n" * (MAX_FILE_BYTES + 1 - len(body)))
        self.assertEqual(
            ("FILE_TOO_LARGE", 0), load_prices_csv(held("A"), self.path))

    def test_the_suffix_decides_between_csv_and_not(self):
        portfolio = held("A")
        for name, code in (("p.csv", "OK"), ("p.CSV", "OK"),
                           ("p.csv.txt", "NOT_CSV_FILE"),
                           ("p.cs", "NOT_CSV_FILE"), (".csv", "OK")):
            with self.subTest(name=name):
                path = os.path.join(self.folder, name)
                with open(path, "w") as handle:
                    handle.write("symbol,price\nA,1\n")
                self.assertEqual(code, load_prices_csv(portfolio, path)[0])


if __name__ == "__main__":
    unittest.main()
