"""White-box tests: branch coverage.

Tool: unittest, with coverage.py (--branch) to measure. Functions under
test: is_finite_number, find_holding, change_cash, sell_holding and
apply_transaction (user story #13). Every decision is made true and false
at least once, so every branch is taken. Each case below is one test, and
the table says which decision outcomes it takes.

is_finite_number
  D1 value is a bool or not a number   T: A1, A2         F: A3
  D2 (try) the number is finite        T: A3             F: A4, A5
  (the overflow handler is taken by A5)
find_holding
  D3 portfolio is None                 T: B1             F: B2
  D4 symbol is not text                T: B2             F: B3
  D5 symbol is not held                T: B3             F: B4
change_cash
  D6 portfolio is None                 T: C1             F: C2
  D7 amount is not finite              T: C2             F: C3
  D8 amount is 0 or too big            T: C3             F: C4
  D9 CASH is held as another type      T: C4             F: C5
  D10 there is no CASH holding         T: C5, C6, C7     F: C8
  D11 (no cash) amount is negative     T: C5             F: C6
  D12 (no cash) 50 holdings            T: C6             F: C7
  D13 new total is below 0             T: C9             F: C8
  D14 new total is 0                   T: C10            F: C8
sell_holding
  D15 the symbol lookup failed         T: E1             F: E2
  D16 quantity is not valid            T: E2             F: E3
  D17 holding is cash                  T: E3             F: E4
  D18 bond and a fraction              T: E4             F: E5
  D19 remaining is below 0             T: E5             F: E6
  D20 remaining is 0                   T: E6             F: E7
apply_transaction
  D21 portfolio is None                T: F1             F: F2
  D22 not a dict                       T: F2             F: F3
  D23 type is not text                 T: F3             F: F4
  D24 type is not known                T: F4             F: F5
  D25 kind is buy                      T: F5, F6         F: F7
  D26 buy of cash                      T: F5             F: F6
  D27 kind is sell                     T: F7             F: F8
  D28 kind is dividend                 T: F8, F9, F10    F: F11
  D29 lookup failed                    T: F8             F: F9
  D30 dividend on cash                 T: F9             F: F10
  D31 amount not valid                 T: F11            F: F10
  D32 kind is withdrawal               T: F12            F: F13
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
    def test_a1_bool(self):
        self.assertFalse(is_finite_number(False))

    def test_a2_text(self):
        self.assertFalse(is_finite_number("1"))

    def test_a3_finite(self):
        self.assertTrue(is_finite_number(-1.5))

    def test_a4_infinite(self):
        self.assertFalse(is_finite_number(float("-inf")))

    def test_a5_overflow(self):
        self.assertFalse(is_finite_number(-10 ** 400))


class TestFindHolding(unittest.TestCase):
    def test_b1_no_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", None), find_holding(None, "A"))

    def test_b2_symbol_not_text(self):
        self.assertEqual(
            ("SYMBOL_NOT_TEXT", None), find_holding(new_portfolio(), []))

    def test_b3_not_held(self):
        self.assertEqual(
            ("NOT_HELD", None), find_holding(new_portfolio(), "A"))

    def test_b4_held(self):
        self.assertEqual(
            "OK", find_holding(new_portfolio(A=("fund", 1)), " a ")[0])


class TestChangeCash(unittest.TestCase):
    def test_c1_no_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", None), change_cash(None, 1))

    def test_c2_amount_not_finite(self):
        self.assertEqual(
            ("AMOUNT_INVALID", None),
            change_cash(new_portfolio(), float("nan")))

    def test_c3_amount_zero(self):
        self.assertEqual(
            ("AMOUNT_INVALID", None), change_cash(new_portfolio(), 0.0))

    def test_c3_amount_too_big(self):
        self.assertEqual(
            ("AMOUNT_INVALID", None), change_cash(new_portfolio(), 1e13))

    def test_c4_cash_held_as_another_type(self):
        self.assertEqual(
            ("ASSET_TYPE_CONFLICT", None),
            change_cash(new_portfolio(CASH=("etf", 1)), -1))

    def test_c5_withdrawal_with_no_cash(self):
        self.assertEqual(
            ("INSUFFICIENT_CASH", None), change_cash(new_portfolio(), -1))

    def test_c6_deposit_with_a_full_portfolio(self):
        self.assertEqual(
            ("HOLDING_LIMIT", None), change_cash(new_portfolio(50), 1))

    def test_c7_deposit_with_room(self):
        portfolio = new_portfolio(49)
        self.assertEqual("OK", change_cash(portfolio, 1)[0])
        self.assertEqual(50, len(portfolio.holdings))

    def test_c8_deposit_with_cash(self):
        portfolio = new_portfolio(CASH=("cash", 3))
        self.assertEqual(("OK", 4), (
            change_cash(portfolio, 1)[0], portfolio.holdings["CASH"].quantity))

    def test_c9_withdraw_too_much(self):
        self.assertEqual(
            ("INSUFFICIENT_CASH", None),
            change_cash(new_portfolio(CASH=("cash", 3)), -4))

    def test_c10_withdraw_everything(self):
        portfolio = new_portfolio(CASH=("cash", 3))
        self.assertEqual("OK", change_cash(portfolio, -3)[0])
        self.assertEqual({}, portfolio.holdings)


class TestSellHolding(unittest.TestCase):
    def sell(self, quantity, **held):
        """Sell `quantity` of A from a portfolio with the holdings given."""
        return sell_holding(new_portfolio(**held), "A", quantity)

    def test_e1_lookup_failed(self):
        self.assertEqual(("NOT_HELD", None), self.sell(1))

    def test_e2_quantity_not_valid(self):
        self.assertEqual(
            ("QUANTITY_INVALID", None), self.sell(-1, A=("etf", 4)))

    def test_e3_cash(self):
        self.assertEqual(
            ("USE_WITHDRAWAL", None), self.sell(1, A=("cash", 4)))

    def test_e4_part_of_a_bond(self):
        self.assertEqual(
            ("BOND_WHOLE_UNITS", None), self.sell(0.5, A=("bond", 4)))

    def test_e5_more_than_held(self):
        self.assertEqual(
            ("INSUFFICIENT_QUANTITY", None), self.sell(5, A=("etf", 4)))

    def test_e6_all(self):
        code, holding = self.sell(4, A=("etf", 4))
        self.assertEqual(("OK", 0), (code, holding.quantity))

    def test_e7_part(self):
        code, holding = self.sell(1, A=("etf", 4))
        self.assertEqual(("OK", 3), (code, holding.quantity))


class TestApplyTransaction(unittest.TestCase):
    def test_f1_no_portfolio(self):
        self.assertEqual(
            ("NO_PORTFOLIO", None), apply_transaction(None, {"type": "buy"}))

    def test_f2_not_a_dict(self):
        self.assertEqual(
            ("TRANSACTION_INVALID", None),
            apply_transaction(new_portfolio(), "deposit"))

    def test_f3_type_not_text(self):
        self.assertEqual(
            ("TYPE_INVALID", None),
            apply_transaction(new_portfolio(), {"type": None}))

    def test_f4_type_unknown(self):
        self.assertEqual(
            ("TYPE_INVALID", None),
            apply_transaction(new_portfolio(), {"type": "swap"}))

    def test_f5_buy_of_cash(self):
        self.assertEqual(
            ("USE_DEPOSIT", None),
            apply_transaction(new_portfolio(), {
                "type": "buy", "asset_type": "cash"}))

    def test_f6_buy(self):
        self.assertEqual("OK", apply_transaction(new_portfolio(), {
            "type": "buy", "symbol": "A", "asset_type": "fund",
            "quantity": 1, "price": 2})[0])

    def test_f7_sell(self):
        self.assertEqual("OK", apply_transaction(
            new_portfolio(A=("fund", 3)),
            {"type": "sell", "symbol": "A", "quantity": 1})[0])

    def test_f8_dividend_lookup_failed(self):
        self.assertEqual(
            ("SYMBOL_NOT_TEXT", None),
            apply_transaction(new_portfolio(), {
                "type": "dividend", "symbol": 5, "amount": 1}))

    def test_f9_dividend_on_cash(self):
        self.assertEqual(
            ("DIVIDEND_ON_CASH", None),
            apply_transaction(new_portfolio(CASH=("cash", 1)), {
                "type": "dividend", "symbol": "CASH", "amount": 1}))

    def test_f10_dividend(self):
        portfolio = new_portfolio(A=("fund", 3))
        self.assertEqual("OK", apply_transaction(portfolio, {
            "type": "dividend", "symbol": "A", "amount": 1})[0])
        self.assertEqual(1, portfolio.holdings["CASH"].quantity)

    def test_f11_amount_not_valid(self):
        self.assertEqual(
            ("AMOUNT_INVALID", None),
            apply_transaction(new_portfolio(), {
                "type": "deposit", "amount": -1}))

    def test_f12_withdrawal(self):
        portfolio = new_portfolio(CASH=("cash", 5))
        self.assertEqual("OK", apply_transaction(portfolio, {
            "type": "withdrawal", "amount": 2})[0])
        self.assertEqual(3, portfolio.holdings["CASH"].quantity)

    def test_f13_deposit(self):
        portfolio = new_portfolio()
        self.assertEqual("OK", apply_transaction(portfolio, {
            "type": "deposit", "amount": 2})[0])
        self.assertEqual(2, portfolio.holdings["CASH"].quantity)


if __name__ == "__main__":
    unittest.main()
