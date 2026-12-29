"""Black-box testing, technique: equivalence partitioning.

Tool: unittest. Functions under test: is_finite_number, find_holding,
change_cash, sell_holding and apply_transaction (user story #13).
Each input is split into classes. One test uses one value from each class,
and the class number (EP1, EP2, ...) is in the test name.

is_finite_number (value)
  EP1 int or float, finite       EP2 int or float, infinite or nan
  EP3 whole number too big for a float   EP4 bool   EP5 not a number

find_holding (portfolio, symbol)
  EP6 no portfolio   EP7 symbol not text   EP8 symbol held (any case,
  spaces)   EP9 symbol not held

change_cash (portfolio, amount)
  EP10 no portfolio   EP11 amount not finite or not a number
  EP12 amount that rounds to 0 or is above the limit
  EP13 deposit when there is no cash   EP14 deposit when cash is held
  EP15 withdrawal with no cash   EP16 withdrawal of part of the cash
  EP17 withdrawal of all of the cash   EP18 withdrawal of more than the cash
  EP19 CASH is held as another type   EP20 deposit when the portfolio is
  full

sell_holding (portfolio, symbol, quantity)
  EP21 symbol errors (from find_holding)   EP22 quantity not valid
  EP23 cash   EP24 bond, fraction   EP25 more than held
  EP26 part of a holding   EP27 all of a holding

apply_transaction (portfolio, transaction)
  EP28 no portfolio   EP29 not a dict   EP30 type missing, not text or
  unknown   EP31 buy   EP32 buy of cash   EP33 sell   EP34 dividend on a
  held symbol   EP35 dividend on an unknown symbol   EP36 dividend on cash
  EP37 deposit   EP38 withdrawal   EP39 amount not valid
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, apply_transaction, change_cash, find_holding,
    is_finite_number, sell_holding)


def make_portfolio(**held):
    """Return a GBP portfolio. Keyword values are (type, quantity)."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol, (asset_type, quantity) in held.items():
        portfolio.holdings[symbol] = Holding(
            symbol, asset_type, quantity, 10.0)
    return portfolio


class TestFiniteNumber(unittest.TestCase):
    def test_ep1_finite_numbers(self):
        for value in (5, -3, 0, 2.5):
            self.assertTrue(is_finite_number(value))

    def test_ep2_infinite_and_nan(self):
        for value in (float("inf"), float("-inf"), float("nan")):
            self.assertFalse(is_finite_number(value))

    def test_ep3_whole_number_too_big_for_a_float(self):
        self.assertFalse(is_finite_number(10 ** 400))

    def test_ep4_bool(self):
        self.assertFalse(is_finite_number(True))

    def test_ep5_not_a_number(self):
        for value in ("5", None, [1], {"a": 1}):
            self.assertFalse(is_finite_number(value))


class TestFindHolding(unittest.TestCase):
    def test_ep6_no_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", None), find_holding(None, "VUSA"))

    def test_ep7_symbol_not_text(self):
        self.assertEqual(
            ("SYMBOL_NOT_TEXT", None),
            find_holding(make_portfolio(), 12))

    def test_ep8_symbol_held(self):
        portfolio = make_portfolio(VUSA=("etf", 3))
        code, holding = find_holding(portfolio, "  vusa ")
        self.assertEqual("OK", code)
        self.assertIs(portfolio.holdings["VUSA"], holding)

    def test_ep9_symbol_not_held(self):
        self.assertEqual(
            ("NOT_HELD", None),
            find_holding(make_portfolio(VUSA=("etf", 3)), "AAPL"))


class TestChangeCash(unittest.TestCase):
    def test_ep10_no_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", None), change_cash(None, 10))

    def test_ep11_amount_not_finite_or_not_a_number(self):
        for amount in ("10", None, True, float("nan"), float("inf")):
            with self.subTest(amount=amount):
                self.assertEqual(
                    ("AMOUNT_INVALID", None),
                    change_cash(make_portfolio(), amount))

    def test_ep12_amount_rounds_to_zero_or_is_too_big(self):
        for amount in (0, 1e-10, 10 ** 13):
            with self.subTest(amount=amount):
                self.assertEqual(
                    ("AMOUNT_INVALID", None),
                    change_cash(make_portfolio(), amount))

    def test_ep13_deposit_with_no_cash(self):
        portfolio = make_portfolio()
        code, cash = change_cash(portfolio, 250.5)
        self.assertEqual("OK", code)
        self.assertEqual(("CASH", "cash", 250.5, 1.0), (
            cash.symbol, cash.asset_type, cash.quantity, cash.average_cost))
        self.assertIs(cash, portfolio.holdings["CASH"])

    def test_ep14_deposit_with_cash(self):
        portfolio = make_portfolio(CASH=("cash", 100))
        code, cash = change_cash(portfolio, 25)
        self.assertEqual(("OK", 125), (code, cash.quantity))

    def test_ep15_withdrawal_with_no_cash(self):
        self.assertEqual(
            ("INSUFFICIENT_CASH", None), change_cash(make_portfolio(), -5))

    def test_ep16_withdrawal_of_part_of_the_cash(self):
        portfolio = make_portfolio(CASH=("cash", 100))
        code, cash = change_cash(portfolio, -30.25)
        self.assertEqual(("OK", 69.75), (code, cash.quantity))

    def test_ep17_withdrawal_of_all_of_the_cash(self):
        portfolio = make_portfolio(CASH=("cash", 100))
        code, cash = change_cash(portfolio, -100)
        self.assertEqual(("OK", 0), (code, cash.quantity))
        self.assertEqual({}, portfolio.holdings)

    def test_ep18_withdrawal_of_more_than_the_cash(self):
        portfolio = make_portfolio(CASH=("cash", 100))
        self.assertEqual(
            ("INSUFFICIENT_CASH", None), change_cash(portfolio, -101))
        self.assertEqual(100, portfolio.holdings["CASH"].quantity)

    def test_ep19_cash_symbol_is_held_as_another_type(self):
        portfolio = make_portfolio(CASH=("stock", 100))
        for amount in (10, -10):
            with self.subTest(amount=amount):
                self.assertEqual(
                    ("ASSET_TYPE_CONFLICT", None),
                    change_cash(portfolio, amount))

    def test_ep20_deposit_when_the_portfolio_is_full(self):
        portfolio = Portfolio("Main", "GIA", "GBP")
        for index in range(50):
            portfolio.holdings["S" + str(index)] = Holding(
                "S" + str(index), "stock", 1, 1.0)
        self.assertEqual(
            ("HOLDING_LIMIT", None), change_cash(portfolio, 10))


class TestSellHolding(unittest.TestCase):
    def test_ep21_symbol_errors(self):
        portfolio = make_portfolio(VUSA=("etf", 10))
        cases = [(None, "VUSA", "NO_PORTFOLIO"), (portfolio, 5,
                 "SYMBOL_NOT_TEXT"), (portfolio, "AAPL", "NOT_HELD")]
        for target, symbol, code in cases:
            with self.subTest(code=code):
                self.assertEqual(
                    (code, None), sell_holding(target, symbol, 1))

    def test_ep22_quantity_not_valid(self):
        for quantity in (-2, 0, "3", None, True, float("nan")):
            with self.subTest(quantity=quantity):
                self.assertEqual(
                    ("QUANTITY_INVALID", None),
                    sell_holding(
                        make_portfolio(VUSA=("etf", 10)), "VUSA", quantity))

    def test_ep23_cash_is_withdrawn_not_sold(self):
        self.assertEqual(
            ("USE_WITHDRAWAL", None),
            sell_holding(make_portfolio(CASH=("cash", 10)), "CASH", 5))

    def test_ep24_part_of_a_bond(self):
        self.assertEqual(
            ("BOND_WHOLE_UNITS", None),
            sell_holding(make_portfolio(GILT=("bond", 10)), "GILT", 2.5))

    def test_ep25_more_than_held(self):
        self.assertEqual(
            ("INSUFFICIENT_QUANTITY", None),
            sell_holding(make_portfolio(VUSA=("etf", 10)), "VUSA", 11))

    def test_ep26_part_of_a_holding(self):
        portfolio = make_portfolio(VUSA=("etf", 10))
        code, holding = sell_holding(portfolio, "vusa", 2.5)
        self.assertEqual(("OK", 7.5, 10.0), (
            code, holding.quantity, holding.average_cost))

    def test_ep27_all_of_a_holding(self):
        portfolio = make_portfolio(VUSA=("etf", 10))
        code, holding = sell_holding(portfolio, "VUSA", 10)
        self.assertEqual(("OK", 0), (code, holding.quantity))
        self.assertEqual({}, portfolio.holdings)


class TestApplyTransaction(unittest.TestCase):
    def test_ep28_no_portfolio(self):
        self.assertEqual(
            ("NO_PORTFOLIO", None),
            apply_transaction(None, {"type": "deposit", "amount": 5}))

    def test_ep29_transaction_is_not_a_dict(self):
        for transaction in (None, "buy", ["deposit"], 5):
            with self.subTest(transaction=transaction):
                self.assertEqual(
                    ("TRANSACTION_INVALID", None),
                    apply_transaction(make_portfolio(), transaction))

    def test_ep30_type_missing_not_text_or_unknown(self):
        for transaction in ({}, {"type": 5}, {"type": "gift"}):
            with self.subTest(transaction=transaction):
                self.assertEqual(
                    ("TYPE_INVALID", None),
                    apply_transaction(make_portfolio(), transaction))

    def test_ep31_buy(self):
        portfolio = make_portfolio()
        code, holding = apply_transaction(portfolio, {
            "type": "buy", "symbol": "vusa", "asset_type": "etf",
            "quantity": 4, "price": 12.5})
        self.assertEqual(("OK", "VUSA", 4, 12.5), (
            code, holding.symbol, holding.quantity, holding.average_cost))

    def test_ep31_buy_in_a_foreign_currency(self):
        portfolio = make_portfolio()
        code, holding = apply_transaction(portfolio, {
            "type": "buy", "symbol": "AAPL", "asset_type": "stock",
            "quantity": 2, "price": 100, "currency": "USD", "fx_rate": 0.8})
        self.assertEqual(("OK", 80.0), (code, holding.average_cost))

    def test_ep31_buy_that_add_holding_rejects(self):
        self.assertEqual(
            ("PRICE_INVALID", None),
            apply_transaction(make_portfolio(), {
                "type": "buy", "symbol": "VUSA", "asset_type": "etf",
                "quantity": 4, "price": 0}))

    def test_ep32_buy_of_cash(self):
        self.assertEqual(
            ("USE_DEPOSIT", None),
            apply_transaction(make_portfolio(), {
                "type": "buy", "symbol": "CASH", "asset_type": "cash",
                "quantity": 4, "price": 1}))

    def test_ep33_sell(self):
        portfolio = make_portfolio(VUSA=("etf", 10))
        code, holding = apply_transaction(
            portfolio, {"type": "Sell", "symbol": "VUSA", "quantity": 4})
        self.assertEqual(("OK", 6), (code, holding.quantity))

    def test_ep34_dividend_on_a_held_symbol(self):
        portfolio = make_portfolio(VUSA=("etf", 10))
        code, cash = apply_transaction(
            portfolio, {"type": "dividend", "symbol": "vusa", "amount": 7})
        self.assertEqual(("OK", "CASH", 7), (code, cash.symbol, cash.quantity))
        self.assertEqual(10, portfolio.holdings["VUSA"].quantity)

    def test_ep35_dividend_on_an_unknown_symbol(self):
        self.assertEqual(
            ("NOT_HELD", None),
            apply_transaction(make_portfolio(), {
                "type": "dividend", "symbol": "VUSA", "amount": 7}))

    def test_ep36_dividend_on_cash(self):
        self.assertEqual(
            ("DIVIDEND_ON_CASH", None),
            apply_transaction(make_portfolio(CASH=("cash", 5)), {
                "type": "dividend", "symbol": "CASH", "amount": 7}))

    def test_ep37_deposit(self):
        portfolio = make_portfolio(CASH=("cash", 5))
        code, cash = apply_transaction(
            portfolio, {"type": "deposit", "amount": 20})
        self.assertEqual(("OK", 25), (code, cash.quantity))

    def test_ep38_withdrawal(self):
        portfolio = make_portfolio(CASH=("cash", 50))
        code, cash = apply_transaction(
            portfolio, {"type": "withdrawal", "amount": 20})
        self.assertEqual(("OK", 30), (code, cash.quantity))

    def test_ep38_withdrawal_of_more_than_the_cash(self):
        self.assertEqual(
            ("INSUFFICIENT_CASH", None),
            apply_transaction(make_portfolio(), {
                "type": "withdrawal", "amount": 1}))

    def test_ep39_amount_not_valid(self):
        for kind in ("deposit", "withdrawal"):
            for amount in (None, "5", 0, -5, True):
                with self.subTest(kind=kind, amount=amount):
                    self.assertEqual(
                        ("AMOUNT_INVALID", None),
                        apply_transaction(
                            make_portfolio(CASH=("cash", 10)),
                            {"type": kind, "amount": amount}))

    def test_ep39_dividend_amount_not_valid(self):
        self.assertEqual(
            ("AMOUNT_INVALID", None),
            apply_transaction(make_portfolio(VUSA=("etf", 1)), {
                "type": "dividend", "symbol": "VUSA", "amount": -1}))


if __name__ == "__main__":
    unittest.main()
