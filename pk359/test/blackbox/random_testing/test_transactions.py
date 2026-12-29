"""Black-box tests: random testing.

Tool: unittest with Python's random module. Inputs are generated from a
fixed seed, so every run is the same. The tests check properties that must
hold for every input, and one test compares apply_transaction with a
simple model (plain dictionaries) over long random sequences of
transactions.
"""

import math
import random
import string
import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, apply_transaction, change_cash, find_holding,
    is_finite_number, sell_holding)

SEED = 3591
RUNS = 300
SYMBOLS = ["VUSA", "AAPL", "GILT", "BTC", "A", "X1"]
TYPES = {"VUSA": "etf", "AAPL": "stock", "GILT": "bond", "BTC": "crypto",
         "A": "fund", "X1": "stock"}
CODES = {
    "OK", "NO_PORTFOLIO", "TRANSACTION_INVALID", "TYPE_INVALID",
    "USE_DEPOSIT", "USE_WITHDRAWAL", "SYMBOL_NOT_TEXT", "NOT_HELD",
    "QUANTITY_INVALID", "BOND_WHOLE_UNITS", "INSUFFICIENT_QUANTITY",
    "DIVIDEND_ON_CASH", "AMOUNT_INVALID", "INSUFFICIENT_CASH",
    "ASSET_TYPE_CONFLICT", "HOLDING_LIMIT", "SYMBOL_INVALID",
    "ASSET_TYPE_INVALID", "CRYPTO_NOT_ALLOWED", "PRICE_INVALID",
    "CURRENCY_UNSUPPORTED", "FX_RATE_MISSING",
}


def snapshot(portfolio):
    """Return the holdings as plain tuples."""
    return {
        symbol: (h.asset_type, h.quantity, h.average_cost)
        for symbol, h in portfolio.holdings.items()}


class TestRandom(unittest.TestCase):
    """Property checks on randomly generated inputs."""

    def setUp(self):
        """Start every test from the same seed."""
        self.random = random.Random(SEED)

    def amount(self, low=0.01, high=5000):
        """Return a random amount with at most 2 decimal places."""
        return round(self.random.uniform(low, high), 2) or low

    def junk(self):
        """Return a random value of any kind."""
        return self.random.choice([
            None, True, False, 0, -1, 7, 2.5, -0.5, float("nan"),
            float("inf"), "", "abc", " vusa ", "CASH", [], {}, (1,),
            10 ** 400, "".join(self.random.choices(
                string.printable, k=self.random.randint(0, 8)))])

    def random_transaction(self):
        """Return a transaction with a mix of good and bad fields."""
        kind = self.random.choice(
            ["buy", "sell", "dividend", "deposit", "withdrawal", "BUY ",
             "gift", None, 5])
        transaction = {"type": kind}
        for key in ("symbol", "asset_type", "quantity", "price", "amount",
                    "currency", "fx_rate"):
            if self.random.random() < 0.8:
                transaction[key] = self.junk() if (
                    self.random.random() < 0.3) else None
        if self.random.random() < 0.7:
            symbol = self.random.choice(SYMBOLS)
            transaction.update(
                symbol=symbol, asset_type=TYPES[symbol],
                quantity=self.random.choice([1, 2, 5, 0.5]),
                price=self.amount(1, 100), amount=self.amount())
        return transaction

    def test_nothing_raises_and_the_code_is_always_known(self):
        """Expected: a (code, holding) pair for any input at all."""
        for _ in range(RUNS * 3):
            portfolio = Portfolio("Main", "GIA", "GBP")
            portfolio.holdings["CASH"] = Holding("CASH", "cash", 50, 1.0)
            portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 5, 10.0)
            transaction = self.random_transaction()
            with self.subTest(transaction=transaction):
                code, holding = apply_transaction(portfolio, transaction)
                self.assertIn(code, CODES)
                self.assertEqual(code == "OK", holding is not None)

    def test_a_refused_transaction_changes_nothing(self):
        """Expected: any code but OK leaves the holdings as they were."""
        for _ in range(RUNS * 3):
            portfolio = Portfolio("Main", "GIA", "GBP")
            portfolio.holdings["CASH"] = Holding("CASH", "cash", 50, 1.0)
            portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 5, 10.0)
            before = snapshot(portfolio)
            transaction = self.random_transaction()
            with self.subTest(transaction=transaction):
                code, _ = apply_transaction(portfolio, transaction)
                if code != "OK":
                    self.assertEqual(before, snapshot(portfolio))

    def test_deposit_then_withdrawal_of_the_same_amount_leaves_no_cash(self):
        """Expected: the CASH holding is gone again."""
        for _ in range(RUNS):
            portfolio = Portfolio("Main", "GIA", "GBP")
            amount = self.amount()
            with self.subTest(amount=amount):
                self.assertEqual(
                    "OK", change_cash(portfolio, amount)[0])
                self.assertEqual(
                    "OK", change_cash(portfolio, -amount)[0])
                self.assertEqual({}, portfolio.holdings)

    def test_cash_is_the_sum_of_the_amounts(self):
        """Expected: deposits and dividends add, withdrawals subtract."""
        for _ in range(RUNS):
            portfolio = Portfolio("Main", "GIA", "GBP")
            portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 5, 10.0)
            total = 0.0
            for _ in range(self.random.randint(1, 12)):
                kind = self.random.choice(
                    ["deposit", "dividend", "withdrawal"])
                amount = self.amount(0.01, 200)
                transaction = {
                    "type": kind, "amount": amount, "symbol": "VUSA"}
                code, _ = apply_transaction(portfolio, transaction)
                if kind == "withdrawal":
                    if total + 1e-9 >= amount:
                        self.assertEqual("OK", code)
                        total = round(total - amount, 8)
                    else:
                        self.assertEqual("INSUFFICIENT_CASH", code)
                else:
                    self.assertEqual("OK", code)
                    total = round(total + amount, 8)
            with self.subTest(total=total):
                cash = portfolio.holdings.get("CASH")
                held = 0 if cash is None else cash.quantity
                self.assertTrue(math.isclose(
                    total, held, abs_tol=1e-6))

    def test_buy_and_sell_follow_a_model(self):
        """Expected: quantities and average costs match a dictionary."""
        for _ in range(RUNS // 3):
            portfolio = Portfolio("Main", "GIA", "GBP")
            model = {}
            for _ in range(self.random.randint(1, 25)):
                symbol = self.random.choice(SYMBOLS[:3])
                quantity = self.random.choice([1, 2, 3, 5])
                if self.random.random() < 0.6:
                    price = self.amount(1, 100)
                    code, _ = apply_transaction(portfolio, {
                        "type": "buy", "symbol": symbol.lower(),
                        "asset_type": TYPES[symbol], "quantity": quantity,
                        "price": price})
                    self.assertEqual("OK", code)
                    held, cost = model.get(symbol, (0, 0.0))
                    model[symbol] = (
                        held + quantity,
                        (held * cost + quantity * price) / (held + quantity))
                else:
                    code, _ = apply_transaction(portfolio, {
                        "type": "sell", "symbol": symbol,
                        "quantity": quantity})
                    held, cost = model.get(symbol, (0, 0.0))
                    if held == 0:
                        self.assertEqual("NOT_HELD", code)
                    elif quantity > held:
                        self.assertEqual("INSUFFICIENT_QUANTITY", code)
                    else:
                        self.assertEqual("OK", code)
                        if held == quantity:
                            del model[symbol]
                        else:
                            model[symbol] = (held - quantity, cost)
            with self.subTest(model=model):
                self.assertEqual(set(model), set(portfolio.holdings))
                for symbol, (held, cost) in model.items():
                    holding = portfolio.holdings[symbol]
                    self.assertEqual(held, holding.quantity)
                    self.assertTrue(math.isclose(
                        cost, holding.average_cost, rel_tol=1e-9))

    def test_a_partial_sell_keeps_the_average_cost(self):
        """Expected: only the quantity changes."""
        for _ in range(RUNS):
            held = self.amount(1, 1000)
            cost = self.amount(1, 500)
            sold = round(self.random.uniform(0.01, held - 0.01), 2)
            portfolio = Portfolio("Main", "GIA", "GBP")
            portfolio.holdings["VUSA"] = Holding("VUSA", "etf", held, cost)
            with self.subTest(held=held, sold=sold):
                code, holding = sell_holding(portfolio, "VUSA", sold)
                self.assertEqual("OK", code)
                self.assertEqual(cost, holding.average_cost)
                self.assertTrue(math.isclose(
                    held - sold, holding.quantity, abs_tol=1e-6))

    def test_find_holding_ignores_case_and_spaces(self):
        """Expected: the same holding for every spelling of a symbol."""
        portfolio = Portfolio("Main", "GIA", "GBP")
        portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 5, 10.0)
        for _ in range(RUNS):
            spelling = "".join(
                self.random.choice([c.lower(), c.upper()]) for c in "VUSA")
            spelling = " " * self.random.randint(0, 3) + spelling + (
                " " * self.random.randint(0, 3))
            with self.subTest(spelling=spelling):
                self.assertIs(
                    portfolio.holdings["VUSA"],
                    find_holding(portfolio, spelling)[1])

    def test_is_finite_number_agrees_with_math_for_numbers(self):
        """Expected: True for every int and float that isfinite accepts."""
        for _ in range(RUNS):
            value = self.random.choice([
                self.random.uniform(-1e300, 1e300),
                self.random.randint(-10 ** 9, 10 ** 9),
                self.random.choice([float("inf"), float("-inf"),
                                    float("nan")])])
            with self.subTest(value=value):
                self.assertEqual(math.isfinite(value), is_finite_number(value))


if __name__ == "__main__":
    unittest.main()
