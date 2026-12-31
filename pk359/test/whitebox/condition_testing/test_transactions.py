"""White-box tests: condition testing.

Tool: unittest. Every single condition in the five functions is made true
and false, including each part of the combined decisions. The other
conditions are held at values that let the function reach the one being
tested. A part of a combined decision after "and" or "or" is only reached
when the part before it lets the function go on. The check was run with a
small script that instruments the source and records every outcome.

is_finite_number
  C1  value is a bool                          T: True        F: 5
  C2  value is not an int or a float           T: "5"         F: 5
  (the result is the answer of math.isfinite, with an overflow handler)
find_holding
  C3  portfolio is None                        C4  symbol not text
  C5  symbol not held
change_cash
  C6  portfolio is None                        C7  amount not finite
  C8  amount is 0 after rounding               C9  amount above 10 ** 12
  C10 cash is held                             C11 held cash is not cash
  C12 no cash is held                          C13 amount is negative
  C14 50 holdings                              C15 total below 0
  C16 total is 0
sell_holding
  C17 symbol lookup failed                     C18 quantity not finite
  C19 quantity rounds to 0 or less             C20 holding is cash
  C21 holding is a bond                        C22 quantity is a fraction
  C23 remaining below 0                        C24 remaining is 0
apply_transaction
  C25 portfolio is None                        C26 not a dict
  C27 type not text                            C28 type not known
  C29 kind is buy                              C30 asset type is cash
  C31 kind is sell                             C32 kind is dividend
  C33 symbol lookup failed                     C34 holding is cash
  C35 amount not finite                        C36 amount is 0 or less
  C37 kind is withdrawal
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, apply_transaction, change_cash, find_holding,
    is_finite_number, sell_holding)


def new_portfolio(count=0, **held):
    """Return a GBP portfolio with `count` stocks and the holdings given."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for index in range(count):
        portfolio.holdings["S" + str(index)] = Holding(
            "S" + str(index), "stock", 1, 1.0)
    for symbol, (asset_type, quantity) in held.items():
        portfolio.holdings[symbol] = Holding(symbol, asset_type, quantity, 5.0)
    return portfolio


class TestIsFiniteNumber(unittest.TestCase):
    def test_c1_true_and_c2_not_reached(self):
        self.assertFalse(is_finite_number(True))

    def test_c1_false_c2_true(self):
        self.assertFalse(is_finite_number("5"))

    def test_c1_false_c2_false_then_isfinite_true_and_false(self):
        self.assertTrue(is_finite_number(5))
        self.assertTrue(is_finite_number(5.5))
        self.assertFalse(is_finite_number(float("inf")))
        self.assertFalse(is_finite_number(10 ** 400))


class TestFindHolding(unittest.TestCase):
    def test_c3_true(self):
        self.assertEqual("NO_PORTFOLIO", find_holding(None, "A")[0])

    def test_c4_true_and_c3_false(self):
        self.assertEqual("SYMBOL_NOT_TEXT", find_holding(
            new_portfolio(), 5)[0])

    def test_c4_false_c5_true(self):
        self.assertEqual("NOT_HELD", find_holding(new_portfolio(), "A")[0])

    def test_c5_false(self):
        self.assertEqual(
            "OK", find_holding(new_portfolio(A=("stock", 1)), "A")[0])


class TestChangeCash(unittest.TestCase):
    def test_c6_true(self):
        self.assertEqual("NO_PORTFOLIO", change_cash(None, 1)[0])

    def test_c7_true_c6_false(self):
        self.assertEqual(
            "AMOUNT_INVALID", change_cash(new_portfolio(), None)[0])

    def test_c8_true(self):
        self.assertEqual("AMOUNT_INVALID", change_cash(new_portfolio(), 0)[0])

    def test_c8_false_c9_true(self):
        self.assertEqual(
            "AMOUNT_INVALID", change_cash(new_portfolio(), 10 ** 12 + 1)[0])

    def test_c9_false_c10_false_c12_true_c13_false_c14_false(self):
        self.assertEqual("OK", change_cash(new_portfolio(), 1)[0])

    def test_c10_true_c11_true(self):
        self.assertEqual("ASSET_TYPE_CONFLICT", change_cash(
            new_portfolio(CASH=("stock", 1)), 1)[0])

    def test_c11_false_c12_false(self):
        self.assertEqual("OK", change_cash(
            new_portfolio(CASH=("cash", 1)), 1)[0])

    def test_c12_true_c13_true(self):
        self.assertEqual(
            "INSUFFICIENT_CASH", change_cash(new_portfolio(), -1)[0])

    def test_c14_true(self):
        self.assertEqual(
            "HOLDING_LIMIT", change_cash(new_portfolio(50), 1)[0])

    def test_c15_true(self):
        self.assertEqual("INSUFFICIENT_CASH", change_cash(
            new_portfolio(CASH=("cash", 1)), -2)[0])

    def test_c15_false_c16_true(self):
        portfolio = new_portfolio(CASH=("cash", 1))
        self.assertEqual("OK", change_cash(portfolio, -1)[0])
        self.assertNotIn("CASH", portfolio.holdings)

    def test_c16_false(self):
        portfolio = new_portfolio(CASH=("cash", 2))
        self.assertEqual("OK", change_cash(portfolio, -1)[0])
        self.assertIn("CASH", portfolio.holdings)


class TestSellHolding(unittest.TestCase):
    def sell(self, quantity, **held):
        """Sell `quantity` of A from a portfolio with the holdings given."""
        return sell_holding(new_portfolio(**held), "A", quantity)[0]

    def test_c17_true(self):
        self.assertEqual("NOT_HELD", self.sell(1))

    def test_c18_true(self):
        self.assertEqual("QUANTITY_INVALID", self.sell(None, A=("stock", 5)))

    def test_c19_true_and_c18_false(self):
        self.assertEqual("QUANTITY_INVALID", self.sell(0, A=("stock", 5)))

    def test_c19_false_c20_true(self):
        self.assertEqual("USE_WITHDRAWAL", self.sell(1, A=("cash", 5)))

    def test_c20_false_c21_true_c22_true(self):
        self.assertEqual("BOND_WHOLE_UNITS", self.sell(1.5, A=("bond", 5)))

    def test_c21_true_c22_false(self):
        self.assertEqual("OK", self.sell(2, A=("bond", 5)))

    def test_c21_false(self):
        self.assertEqual("OK", self.sell(1.5, A=("stock", 5)))

    def test_c23_true(self):
        self.assertEqual("INSUFFICIENT_QUANTITY", self.sell(6, A=("stock", 5)))

    def test_c23_false_c24_true(self):
        self.assertEqual("OK", self.sell(5, A=("stock", 5)))

    def test_c24_false(self):
        self.assertEqual("OK", self.sell(4, A=("stock", 5)))


class TestApplyTransaction(unittest.TestCase):
    def code(self, transaction, target="new", **held):
        """Return the code for a transaction on a new portfolio."""
        if target == "new":
            target = new_portfolio(**held)
        return apply_transaction(target, transaction)[0]

    def test_c25_true(self):
        self.assertEqual("NO_PORTFOLIO", self.code({"type": "buy"}, None))

    def test_c26_true(self):
        self.assertEqual("TRANSACTION_INVALID", self.code(None))

    def test_c27_true(self):
        self.assertEqual("TYPE_INVALID", self.code({"type": 1}))

    def test_c28_true(self):
        self.assertEqual("TYPE_INVALID", self.code({"type": "gift"}))

    def test_c28_false_c29_true_c30_true(self):
        self.assertEqual("USE_DEPOSIT", self.code(
            {"type": "buy", "asset_type": "cash"}))

    def test_c29_true_c30_false(self):
        self.assertEqual("OK", self.code({
            "type": "buy", "symbol": "A", "asset_type": "stock",
            "quantity": 1, "price": 1}))

    def test_c29_false_c31_true(self):
        self.assertEqual("OK", self.code(
            {"type": "sell", "symbol": "A", "quantity": 1},
            A=("stock", 2)))

    def test_c31_false_c32_true_c33_true(self):
        self.assertEqual("NOT_HELD", self.code(
            {"type": "dividend", "symbol": "A", "amount": 1}))

    def test_c33_false_c34_true(self):
        self.assertEqual("DIVIDEND_ON_CASH", self.code(
            {"type": "dividend", "symbol": "CASH", "amount": 1},
            CASH=("cash", 2)))

    def test_c34_false_c35_false_c36_false(self):
        self.assertEqual("OK", self.code(
            {"type": "dividend", "symbol": "A", "amount": 1},
            A=("stock", 2)))

    def test_c32_false_c35_true(self):
        self.assertEqual("AMOUNT_INVALID", self.code({"type": "deposit"}))

    def test_c35_false_c36_true(self):
        self.assertEqual("AMOUNT_INVALID", self.code(
            {"type": "deposit", "amount": 0}))

    def test_c37_true(self):
        self.assertEqual("OK", self.code(
            {"type": "withdrawal", "amount": 1}, CASH=("cash", 2)))

    def test_c37_false(self):
        self.assertEqual("OK", self.code({"type": "deposit", "amount": 1}))


if __name__ == "__main__":
    unittest.main()
