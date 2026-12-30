"""Black-box tests: category partition.

Tool: unittest. The specifications are update_prices.txt,
parse_prices_csv.txt and load_prices_csv.txt, written in TSL (Test
Specification Language). The test frames in the .tsl files follow the TSL
rules: each [error] choice gets one frame of its own, and the other choices
are combined, with [property] and [if] selectors (for example, a choice for
a skipped symbol only goes with the "skip" setting). The frames were made
with a short script. Replace the .tsl files with the output of the
TSLgenerator tool if the course tool is available; the specifications are
written to be valid input for it.

Each test runs every frame of its function as a sub-test. The expected
results are worked out from the specification:
  update_prices      20 frames: 10 errors and 10 valid
  parse_prices_csv   16 frames: 12 errors and 4 valid
  load_prices_csv    17 frames: 11 errors and 6 valid
"""

import os
import shutil
import tempfile
import unittest
from unittest import mock

from investment_assistant.portfolio import (
    MAX_FILE_BYTES, Holding, Portfolio, load_prices_csv, parse_prices_csv,
    update_prices)


def make_portfolio():
    """Return a portfolio that holds VUSA, AAPL and some cash."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 10.0)
    portfolio.holdings["AAPL"] = Holding("AAPL", "stock", 2, 100.0)
    portfolio.holdings["CASH"] = Holding("CASH", "cash", 50, 1.0)
    return portfolio


# UPDATE_PRICES-BEGIN
UPDATE_PRICES_FRAMES = [
    (1, True, {"Portfolio": "missing"}),
    (2, True, {"Prices": "not a dict"}),
    (3, True, {"Prices": "empty"}),
    (4, True, {"Symbol": "not text"}),
    (5, True, {"Symbol": "not held"}),
    (6, True, {"Symbol": "cash"}),
    (7, True, {"Price": "not a number"}),
    (8, True, {"Price": "zero or less"}),
    (9, True, {"Price": "not finite"}),
    (10, True, {"Repeats": "same symbol twice"}),
    (11, False,
     {"Portfolio": "present", "Prices": "one entry",
      "Unknown symbols": "are errors", "Symbol": "held", "Price": "valid"}),
    (12, False,
     {"Portfolio": "present", "Prices": "one entry",
      "Unknown symbols": "are errors", "Symbol": "held, other case and spaces",
      "Price": "valid"}),
    (13, False,
     {"Portfolio": "present", "Prices": "one entry",
      "Unknown symbols": "are skipped", "Symbol": "held", "Price": "valid"}),
    (14, False,
     {"Portfolio": "present", "Prices": "one entry",
      "Unknown symbols": "are skipped",
      "Symbol": "held, other case and spaces", "Price": "valid"}),
    (15, False,
     {"Portfolio": "present", "Prices": "one entry",
      "Unknown symbols": "are skipped", "Symbol": "not held, skipped",
      "Price": "valid"}),
    (16, False,
     {"Portfolio": "present", "Prices": "several entries",
      "Unknown symbols": "are errors", "Symbol": "held", "Price": "valid",
      "Repeats": "different symbols"}),
    (17, False,
     {"Portfolio": "present", "Prices": "several entries",
      "Unknown symbols": "are errors", "Symbol": "held, other case and spaces",
      "Price": "valid", "Repeats": "different symbols"}),
    (18, False,
     {"Portfolio": "present", "Prices": "several entries",
      "Unknown symbols": "are skipped", "Symbol": "held", "Price": "valid",
      "Repeats": "different symbols"}),
    (19, False,
     {"Portfolio": "present", "Prices": "several entries",
      "Unknown symbols": "are skipped",
      "Symbol": "held, other case and spaces", "Price": "valid",
      "Repeats": "different symbols"}),
    (20, False,
     {"Portfolio": "present", "Prices": "several entries",
      "Unknown symbols": "are skipped", "Symbol": "not held, skipped",
      "Price": "valid", "Repeats": "different symbols"}),
]
# UPDATE_PRICES-END

# PARSE_PRICES_CSV-BEGIN
PARSE_PRICES_CSV_FRAMES = [
    (1, True, {"Text": "not text"}),
    (2, True, {"Text": "empty"}),
    (3, True, {"Text": "header wrong"}),
    (4, True, {"Text": "header only"}),
    (5, True, {"Row": "wrong number of cells"}),
    (6, True, {"Row": "symbol not valid"}),
    (7, True, {"Row": "same symbol twice"}),
    (8, True, {"Row": "price not in digits"}),
    (9, True, {"Row": "price zero"}),
    (10, True, {"Row": "price too big"}),
    (11, True, {"Row": "more than 1000 rows"}),
    (12, True, {"Row": "cell too large"}),
    (13, False, {"Text": "has rows", "Row": "valid", "Layout": "plain"}),
    (14, False, {"Text": "has rows", "Row": "valid", "Layout": "blank lines"}),
    (15, False,
     {"Text": "has rows", "Row": "valid", "Layout": "capitals and spaces"}),
    (16, False,
     {"Text": "has rows", "Row": "valid", "Layout": "quoted cells"}),
]
# PARSE_PRICES_CSV-END

# LOAD_PRICES_CSV-BEGIN
LOAD_PRICES_CSV_FRAMES = [
    (1, True, {"Portfolio": "missing"}),
    (2, True, {"Path": "not text"}),
    (3, True, {"Path": "blank"}),
    (4, True, {"Path": "not .csv"}),
    (5, True, {"Path": "missing file"}),
    (6, True, {"Path": "directory"}),
    (7, True, {"File": "empty"}),
    (8, True, {"File": "too large"}),
    (9, True, {"File": "not UTF-8"}),
    (10, True, {"File": "cannot be read"}),
    (11, True, {"Content": "has an error"}),
    (12, False,
     {"Portfolio": "present", "Path": ".csv file", "File": "normal",
      "Content": "held symbols only"}),
    (13, False,
     {"Portfolio": "present", "Path": ".csv file", "File": "normal",
      "Content": "unheld symbols only"}),
    (14, False,
     {"Portfolio": "present", "Path": ".csv file", "File": "normal",
      "Content": "held and unheld symbols"}),
    (15, False,
     {"Portfolio": "present", "Path": ".CSV file", "File": "normal",
      "Content": "held symbols only"}),
    (16, False,
     {"Portfolio": "present", "Path": ".CSV file", "File": "normal",
      "Content": "unheld symbols only"}),
    (17, False,
     {"Portfolio": "present", "Path": ".CSV file", "File": "normal",
      "Content": "held and unheld symbols"}),
]
# LOAD_PRICES_CSV-END

UPDATE_ERRORS = {
    ("Portfolio", "missing"): (None, {"VUSA": 12.5}, "NO_PORTFOLIO"),
    ("Prices", "not a dict"): ("p", [("VUSA", 12.5)], "PRICES_INVALID"),
    ("Prices", "empty"): ("p", {}, "PRICES_INVALID"),
    ("Symbol", "not text"): ("p", {5: 12.5}, "SYMBOL_NOT_TEXT"),
    ("Symbol", "not held"): ("p", {"MSFT": 12.5}, "NOT_HELD"),
    ("Symbol", "cash"): ("p", {"CASH": 1}, "CASH_PRICE_FIXED"),
    ("Price", "not a number"): ("p", {"VUSA": "12.5"}, "PRICE_INVALID"),
    ("Price", "zero or less"): ("p", {"VUSA": 0}, "PRICE_INVALID"),
    ("Price", "not finite"): (
        "p", {"VUSA": float("inf")}, "PRICE_INVALID"),
    ("Repeats", "same symbol twice"): (
        "p", {"VUSA": 1, "vusa": 2}, "DUPLICATE_SYMBOL"),
}

CSV_ERRORS = {
    ("Text", "not text"): (None, "CSV_NOT_TEXT"),
    ("Text", "empty"): ("", "CSV_EMPTY"),
    ("Text", "header wrong"): ("ticker,price\nA,1", "CSV_HEADER_INVALID"),
    ("Text", "header only"): ("symbol,price\n", "CSV_NO_PRICES"),
    ("Row", "wrong number of cells"): (
        "symbol,price\nA,1,2", "CSV_ROW_INVALID:2"),
    ("Row", "symbol not valid"): ("symbol,price\nA B,1", "SYMBOL_INVALID:2"),
    ("Row", "same symbol twice"): (
        "symbol,price\nA,1\nA,2", "DUPLICATE_SYMBOL:3"),
    ("Row", "price not in digits"): ("symbol,price\nA,1e3", "PRICE_INVALID:2"),
    ("Row", "price zero"): ("symbol,price\nA,0", "PRICE_INVALID:2"),
    ("Row", "price too big"): (
        "symbol,price\nA,1" + "0" * 309, "PRICE_INVALID:2"),
    ("Row", "more than 1000 rows"): (
        "symbol,price\n" + "\n".join("S%d,1" % i for i in range(1001)),
        "TOO_MANY_ROWS"),
    ("Row", "cell too large"): (
        "symbol,price\nA," + "9" * 200000, "CSV_INVALID"),
}

CSV_LAYOUTS = {
    "plain": "symbol,price\nA,1.5\nBB,20\n",
    "blank lines": "\nsymbol,price\n\nA,1.5\n\nBB,20\n\n",
    "capitals and spaces": " Symbol , PRICE \n a ,1.5\n bb , 20 \n",
    "quoted cells": '"symbol","price"\n"A","1.5"\n"BB","20"\n',
}


class TestCategoryPartition(unittest.TestCase):
    """Tests built from the frames."""

    def test_update_prices_frames(self):
        for number, error, choices in UPDATE_PRICES_FRAMES:
            with self.subTest(frame=number):
                portfolio = make_portfolio()
                if error:
                    (key, value), = choices.items()
                    target, prices, code = UPDATE_ERRORS[(key, value)]
                    target = portfolio if target == "p" else None
                    self.assertEqual(
                        (code, 0), update_prices(target, prices))
                    self.assertEqual({}, portfolio.prices)
                    continue
                several = choices["Prices"] == "several entries"
                skip = choices["Unknown symbols"] == "are skipped"
                symbol = choices["Symbol"]
                first, second = {
                    "held": ("VUSA", "AAPL"),
                    "held, other case and spaces": (" vusa ", "aapl"),
                    "not held, skipped": ("MSFT", "VUSA"),
                }[symbol]
                prices = {first: 12.5}
                if several:
                    prices[second] = 190.0
                code, count = update_prices(portfolio, prices, skip)
                expected = {}
                if symbol != "not held, skipped":
                    expected[first.strip().upper()] = 12.5
                if several:
                    expected[second.strip().upper()] = 190.0
                self.assertEqual(("OK", len(expected)), (code, count))
                self.assertEqual(expected, portfolio.prices)

    def test_parse_prices_csv_frames(self):
        for number, error, choices in PARSE_PRICES_CSV_FRAMES:
            with self.subTest(frame=number):
                if error:
                    (key, value), = choices.items()
                    text, code = CSV_ERRORS[(key, value)]
                    self.assertEqual((code, {}), parse_prices_csv(text))
                else:
                    text = CSV_LAYOUTS[choices["Layout"]]
                    self.assertEqual(
                        ("OK", {"A": 1.5, "BB": 20.0}),
                        parse_prices_csv(text))

    def test_load_prices_csv_frames(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        content = {
            "held symbols only": (b"symbol,price\nVUSA,12.5\nAAPL,190\n", 2),
            "unheld symbols only": (b"symbol,price\nMSFT,400\n", 0),
            "held and unheld symbols": (
                b"symbol,price\nMSFT,400\nVUSA,12.5\n", 1),
        }

        def write(name, data):
            path = os.path.join(folder, name)
            with open(path, "wb") as handle:
                handle.write(data)
            return path

        for number, error, choices in LOAD_PRICES_CSV_FRAMES:
            with self.subTest(frame=number):
                portfolio = make_portfolio()
                if error:
                    (key, value), = choices.items()
                    if (key, value) == ("Portfolio", "missing"):
                        result = load_prices_csv(
                            None, write("a.csv", b"symbol,price\nA,1"))
                        code = "NO_PORTFOLIO"
                    elif key == "Path":
                        os.makedirs(os.path.join(folder, "d.csv"),
                                    exist_ok=True)
                        path = {
                            "not text": None, "blank": "  ",
                            "not .csv": write("a.txt", b"x"),
                            "missing file": os.path.join(folder, "no.csv"),
                            "directory": os.path.join(folder, "d.csv"),
                        }[value]
                        result = load_prices_csv(portfolio, path)
                        code = {
                            "not text": "PATH_INVALID",
                            "blank": "PATH_INVALID",
                            "not .csv": "NOT_CSV_FILE",
                            "missing file": "NO_FILE",
                            "directory": "PATH_IS_DIRECTORY"}[value]
                    elif key == "File":
                        data = {
                            "empty": b"",
                            "too large": b"x" * (MAX_FILE_BYTES + 1),
                            "not UTF-8": b"symbol,price\n\xff",
                            "cannot be read": b"symbol,price\nA,1",
                        }[value]
                        path = write("f.csv", data)
                        if value == "cannot be read":
                            with mock.patch("builtins.open",
                                            side_effect=OSError):
                                result = load_prices_csv(portfolio, path)
                        else:
                            result = load_prices_csv(portfolio, path)
                        code = {
                            "empty": "EMPTY_FILE",
                            "too large": "FILE_TOO_LARGE",
                            "not UTF-8": "NOT_TEXT",
                            "cannot be read": "READ_FAILED"}[value]
                    else:
                        path = write("e.csv", b"symbol,price\nVUSA,zero\n")
                        result = load_prices_csv(portfolio, path)
                        code = "PRICE_INVALID:2"
                    self.assertEqual((code, 0), result)
                    self.assertEqual({}, portfolio.prices)
                else:
                    name = "v.csv"
                    if choices["Path"] == ".CSV file":
                        name = "v.CSV"
                    data, count = content[choices["Content"]]
                    path = write(name, data)
                    self.assertEqual(
                        ("OK", count), load_prices_csv(portfolio, path))
                    self.assertEqual(count, len(portfolio.prices))

    def test_frame_counts(self):
        """Errors and valid frames, as listed in the module note."""
        for frames, errors, total in (
                (UPDATE_PRICES_FRAMES, 10, 20),
                (PARSE_PRICES_CSV_FRAMES, 12, 16),
                (LOAD_PRICES_CSV_FRAMES, 11, 17)):
            self.assertEqual(errors, sum(1 for _, e, _ in frames if e))
            self.assertEqual(total, len(frames))


if __name__ == "__main__":
    unittest.main()
