"""Black-box tests: random testing.

Tool: unittest with Python's random module. Inputs are generated from a
fixed seed, so every run is the same. The tests check properties that must
hold for every input: a price table written as CSV is read back unchanged,
text of any kind never makes the reader crash, a refused update changes
nothing, and loading a file gives the same result as reading its text.
"""

import os
import random
import shutil
import string
import tempfile
import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, load_prices_csv, parse_prices_csv, update_prices)

SEED = 3591
RUNS = 300
SYMBOLS = ["VUSA", "AAPL", "GILT", "BTC", "A", "X1", "MSFT", "TSLA"]
CSV_CODES = {
    "OK", "CSV_NOT_TEXT", "CSV_EMPTY", "CSV_HEADER_INVALID", "CSV_NO_PRICES",
    "TOO_MANY_ROWS", "CSV_INVALID"}
CSV_ROW_CODES = {"CSV_ROW_INVALID", "SYMBOL_INVALID", "DUPLICATE_SYMBOL",
                 "PRICE_INVALID"}
UPDATE_CODES = {
    "OK", "NO_PORTFOLIO", "PRICES_INVALID", "SYMBOL_NOT_TEXT", "NOT_HELD",
    "CASH_PRICE_FIXED", "PRICE_INVALID", "DUPLICATE_SYMBOL"}


def portfolio_holding(symbols):
    """Return a portfolio that holds the symbols (and some cash)."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol in symbols:
        portfolio.holdings[symbol] = Holding(symbol, "stock", 3, 5.0)
    portfolio.holdings["CASH"] = Holding("CASH", "cash", 10, 1.0)
    return portfolio


class TestRandom(unittest.TestCase):
    """Property checks on randomly generated inputs."""

    def setUp(self):
        """Start every test from the same seed."""
        self.random = random.Random(SEED)
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)

    def price_text(self):
        """Return a price written in digits with 0 to 6 decimal places."""
        whole = str(self.random.randint(0, 99999))
        places = self.random.randint(0, 6)
        if places == 0:
            return whole if whole != "0" else "1"
        text = whole + "." + "".join(
            self.random.choice(string.digits) for _ in range(places))
        return text if float(text) > 0 else "0.5"

    def random_table(self):
        """Return a dict of symbol to price text, 1 to 8 symbols."""
        count = self.random.randint(1, len(SYMBOLS))
        return {symbol: self.price_text()
                for symbol in self.random.sample(SYMBOLS, count)}

    def csv_text(self, table):
        """Write the table as CSV with random blank lines and spacing."""
        lines = ["symbol,price"]
        for symbol, price in table.items():
            if self.random.random() < 0.3:
                symbol = symbol.lower()
            pad = " " * self.random.randint(0, 2)
            lines.append(pad + symbol + pad + "," + pad + price + pad)
            if self.random.random() < 0.3:
                lines.append("")
        ending = self.random.choice(["\n", "\r\n"])
        return ending.join(lines) + ending

    def test_a_table_written_as_csv_is_read_back_unchanged(self):
        """Expected: the same symbols with the same prices."""
        for _ in range(RUNS):
            table = self.random_table()
            text = self.csv_text(table)
            with self.subTest(table=table):
                code, prices = parse_prices_csv(text)
                self.assertEqual("OK", code)
                self.assertEqual(
                    {s: float(p) for s, p in table.items()}, prices)

    def test_any_text_gives_a_known_code_and_never_raises(self):
        """Expected: a (code, dict) pair, with an empty dict on an error."""
        alphabet = string.printable + "\ufeff£é"
        for _ in range(RUNS * 3):
            text = "".join(self.random.choices(
                alphabet, k=self.random.randint(0, 60)))
            if self.random.random() < 0.5:
                text = "symbol,price\n" + text
            with self.subTest(text=text):
                code, prices = parse_prices_csv(text)
                self.assertIn(code.split(":")[0],
                              CSV_CODES | CSV_ROW_CODES)
                self.assertEqual(code == "OK", bool(prices))
                if code != "OK":
                    self.assertEqual({}, prices)

    def test_a_refused_update_changes_nothing(self):
        """Expected: any code but OK leaves portfolio.prices as it was."""
        junk = [None, 0, -1, "9", True, float("nan"), float("inf"), 4.5, 12]
        for _ in range(RUNS * 2):
            portfolio = portfolio_holding(SYMBOLS[:4])
            portfolio.prices["VUSA"] = 7.0
            before = dict(portfolio.prices)
            prices = {
                self.random.choice(SYMBOLS + ["cash", 5, " vusa "]):
                self.random.choice(junk)
                for _ in range(self.random.randint(0, 4))}
            skip = self.random.random() < 0.5
            with self.subTest(prices=prices, skip=skip):
                code, count = update_prices(portfolio, prices, skip)
                self.assertIn(code, UPDATE_CODES)
                if code != "OK":
                    self.assertEqual(0, count)
                    self.assertEqual(before, portfolio.prices)
                else:
                    self.assertLessEqual(count, len(prices))

    def test_valid_prices_are_all_kept(self):
        """Expected: every held symbol ends with the price that was given."""
        for _ in range(RUNS):
            portfolio = portfolio_holding(SYMBOLS[:4])
            prices = {
                symbol: round(self.random.uniform(0.01, 5000), 2) or 0.01
                for symbol in self.random.sample(SYMBOLS[:4], 3)}
            with self.subTest(prices=prices):
                self.assertEqual(
                    ("OK", 3), update_prices(portfolio, prices))
                self.assertEqual(prices, portfolio.prices)

    def test_loading_a_file_equals_reading_its_text(self):
        """Expected: the same prices, for the held symbols only."""
        path = os.path.join(self.folder, "prices.csv")
        for _ in range(RUNS // 3):
            table = self.random_table()
            text = self.csv_text(table)
            with open(path, "w", newline="") as handle:
                handle.write(text)
            portfolio = portfolio_holding(SYMBOLS[:4])
            code, count = load_prices_csv(portfolio, path)
            parsed = parse_prices_csv(text)[1]
            expected = {s: p for s, p in parsed.items() if s in SYMBOLS[:4]}
            with self.subTest(table=table):
                self.assertEqual(("OK", len(expected)), (code, count))
                self.assertEqual(expected, portfolio.prices)


if __name__ == "__main__":
    unittest.main()
