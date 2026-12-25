"""Black-box tests: random testing.

Tool: unittest with Python's random module. Inputs are generated from a
fixed seed, so every run is the same. The tests check properties that must
hold for every input, not single expected values.
"""

import math
import random
import string
import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, add_holding)

SEED = 3591
RUNS = 300
CODES = {
    "OK", "NO_PORTFOLIO", "SYMBOL_NOT_TEXT", "SYMBOL_INVALID",
    "ASSET_TYPE_INVALID", "CRYPTO_NOT_ALLOWED", "QUANTITY_INVALID",
    "BOND_WHOLE_UNITS", "PRICE_INVALID", "CURRENCY_UNSUPPORTED",
    "FX_RATE_MISSING", "HOLDING_LIMIT", "ASSET_TYPE_CONFLICT",
}


class TestRandom(unittest.TestCase):
    """Property checks on randomly generated inputs."""

    def setUp(self):
        """Start every test from the same seed."""
        self.random = random.Random(SEED)

    def number(self, low, high):
        """Return a random number with at most 4 decimal places."""
        return round(self.random.uniform(low, high), 4) or low

    def symbol(self):
        """Return a random valid symbol of 1 to 12 characters."""
        length = self.random.randint(1, 12)
        return "".join(
            self.random.choice(string.ascii_uppercase + string.digits)
            for _ in range(length))

    def test_new_holding_has_the_quantity_and_the_converted_price(self):
        """Expected: quantity as given, average cost = price * rate."""
        for _ in range(RUNS):
            portfolio = Portfolio("Main", "GIA", "GBP")
            symbol, quantity = self.symbol(), self.number(0.001, 5000)
            price, rate = self.number(0.01, 5000), self.number(0.1, 3)
            currency = self.random.choice(["GBP", "USD", "EUR"])
            with self.subTest(symbol=symbol, currency=currency):
                code, holding = add_holding(
                    portfolio, symbol, "stock", quantity, price, currency,
                    rate)
                expected = price if currency == "GBP" else price * rate
                self.assertEqual("OK", code)
                self.assertEqual(quantity, holding.quantity)
                self.assertTrue(
                    math.isclose(expected, holding.average_cost))

    def test_merge_adds_quantities_and_keeps_the_total_cost(self):
        """Expected: quantity is the sum, and quantity * cost is the sum."""
        for _ in range(RUNS):
            portfolio = Portfolio("Main", "GIA", "GBP")
            q1, p1 = self.number(0.01, 1000), self.number(0.01, 1000)
            q2, p2 = self.number(0.01, 1000), self.number(0.01, 1000)
            with self.subTest(q1=q1, p1=p1, q2=q2, p2=p2):
                add_holding(portfolio, "VUSA", "etf", q1, p1)
                code, holding = add_holding(portfolio, "VUSA", "etf", q2, p2)
                self.assertEqual("OK", code)
                self.assertEqual(1, len(portfolio.holdings))
                self.assertTrue(math.isclose(q1 + q2, holding.quantity))
                self.assertTrue(math.isclose(
                    q1 * p1 + q2 * p2,
                    holding.quantity * holding.average_cost))

    def test_average_cost_stays_between_the_prices_paid(self):
        """Expected: the average cost is never below the lowest price paid
        and never above the highest."""
        for _ in range(RUNS):
            portfolio = Portfolio("Main", "GIA", "GBP")
            prices = []
            for _ in range(self.random.randint(2, 8)):
                price = self.number(1, 1000)
                prices.append(price)
                _, holding = add_holding(
                    portfolio, "VUSA", "etf", self.number(0.1, 100), price)
            with self.subTest(prices=prices):
                self.assertGreaterEqual(
                    holding.average_cost, min(prices) - 1e-9)
                self.assertLessEqual(
                    holding.average_cost, max(prices) + 1e-9)

    def test_symbols_are_stored_trimmed_and_in_upper_case(self):
        """Expected: the stored symbol is the upper case, trimmed text."""
        for _ in range(RUNS):
            symbol = self.symbol()
            messy = " " + "".join(
                self.random.choice([c.lower(), c.upper()]) for c in symbol
            ) + "  "
            portfolio = Portfolio("Main", "GIA", "GBP")
            with self.subTest(messy=messy):
                code, holding = add_holding(
                    portfolio, messy, "stock", 1, 10.0)
                self.assertEqual("OK", code)
                self.assertEqual(symbol, holding.symbol)
                self.assertIn(symbol, portfolio.holdings)

    def test_quantity_or_price_not_above_zero_is_rejected(self):
        """Expected: QUANTITY_INVALID or PRICE_INVALID, nothing stored."""
        for _ in range(RUNS):
            bad = -self.number(0, 1000)
            portfolio = Portfolio("Main", "GIA", "GBP")
            with self.subTest(bad=bad):
                self.assertEqual(
                    ("QUANTITY_INVALID", None),
                    add_holding(portfolio, "VUSA", "etf", bad, 10.0))
                self.assertEqual(
                    ("PRICE_INVALID", None),
                    add_holding(portfolio, "VUSA", "etf", 1, bad))
                self.assertEqual({}, portfolio.holdings)

    def test_bonds_need_whole_units(self):
        """Expected: a whole quantity is accepted and a fraction is not."""
        for _ in range(RUNS):
            whole = self.random.randint(1, 1000)
            fraction = whole + self.random.choice([0.25, 0.5, 0.75])
            with self.subTest(whole=whole, fraction=fraction):
                code, _ = add_holding(
                    Portfolio("Main", "GIA", "GBP"), "GILT", "bond",
                    whole, 99.0)
                self.assertEqual("OK", code)
                result = add_holding(
                    Portfolio("Main", "GIA", "GBP"), "GILT", "bond",
                    fraction, 99.0)
                self.assertEqual(("BOND_WHOLE_UNITS", None), result)

    def test_any_input_gives_a_known_code_and_a_consistent_result(self):
        """Expected: a known code. An error leaves the holdings unchanged."""
        symbols = [self.symbol(), "ab cd", "", 5, None, "A" * 13]
        assets = ["stock", "etf", "fund", "bond", "cash", "crypto", "gold"]
        quantities = [-1, 0, 0.5, 1, 2, 7.5, "3", None, True]
        prices = [-5, 0, 0.01, 10, "9", None]
        currencies = ["GBP", "USD", "EUR", "JPY", None]
        rates = [None, 0, -1, 0.8, 1.25]
        for _ in range(RUNS):
            portfolio = Portfolio(
                "Main", self.random.choice(["GIA", "ISA", "SIPP", "JISA"]),
                self.random.choice(["GBP", "USD", "EUR"]))
            portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 5, 30.0)
            before = {k: (h.asset_type, h.quantity, h.average_cost)
                      for k, h in portfolio.holdings.items()}
            inputs = (
                self.random.choice(symbols), self.random.choice(assets),
                self.random.choice(quantities), self.random.choice(prices),
                self.random.choice(currencies), self.random.choice(rates))
            with self.subTest(inputs=inputs):
                code, holding = add_holding(portfolio, *inputs)
                self.assertIn(code, CODES)
                after = {k: (h.asset_type, h.quantity, h.average_cost)
                         for k, h in portfolio.holdings.items()}
                if code == "OK":
                    self.assertIn(holding, portfolio.holdings.values())
                    self.assertGreater(holding.quantity, 0)
                    self.assertGreater(holding.average_cost, 0)
                else:
                    self.assertIsNone(holding)
                    self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
