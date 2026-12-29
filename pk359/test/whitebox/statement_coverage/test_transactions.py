"""White-box testing, technique: statement coverage.

Tool: unittest, with coverage.py to measure. Functions under test:
is_finite_number, find_holding, change_cash, sell_holding and
apply_transaction (user story #13). There is one test for each return
statement and for each other statement that the return tests do not reach
(the new CASH holding, the sale of a whole holding), so every statement of
the five functions runs at least once.
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, apply_transaction, change_cash, find_holding,
    is_finite_number, sell_holding)


def new_portfolio(**held):
    """Return a GBP portfolio. Values are (asset type, quantity)."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol, (asset_type, quantity) in held.items():
        portfolio.holdings[symbol] = Holding(symbol, asset_type, quantity, 5.0)
    return portfolio


class IsFiniteNumberStatements(unittest.TestCase):
    def test_bool_returns_false(self):
        self.assertFalse(is_finite_number(True))

    def test_text_returns_false(self):
        self.assertFalse(is_finite_number("1"))

    def test_finite_number_returns_true(self):
        self.assertTrue(is_finite_number(4))

    def test_huge_whole_number_hits_the_overflow_handler(self):
        self.assertFalse(is_finite_number(10 ** 400))


class FindHoldingStatements(unittest.TestCase):
    def test_no_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", None), find_holding(None, "A"))

    def test_symbol_not_text(self):
        self.assertEqual(
            ("SYMBOL_NOT_TEXT", None), find_holding(new_portfolio(), 1))

    def test_not_held(self):
        self.assertEqual(
            ("NOT_HELD", None), find_holding(new_portfolio(), "A"))

    def test_held(self):
        portfolio = new_portfolio(A=("stock", 1))
        self.assertEqual(
            ("OK", portfolio.holdings["A"]), find_holding(portfolio, "a"))


class ChangeCashStatements(unittest.TestCase):
    def test_no_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", None), change_cash(None, 5))

    def test_amount_not_a_number(self):
        self.assertEqual(
            ("AMOUNT_INVALID", None), change_cash(new_portfolio(), "5"))

    def test_amount_rounds_to_zero(self):
        self.assertEqual(
            ("AMOUNT_INVALID", None), change_cash(new_portfolio(), 1e-9))

    def test_cash_symbol_held_as_a_stock(self):
        self.assertEqual(
            ("ASSET_TYPE_CONFLICT", None),
            change_cash(new_portfolio(CASH=("stock", 5)), 5))

    def test_withdrawal_with_no_cash(self):
        self.assertEqual(
            ("INSUFFICIENT_CASH", None), change_cash(new_portfolio(), -5))

    def test_deposit_into_a_full_portfolio(self):
        portfolio = new_portfolio(
            **{"S" + str(i): ("stock", 1) for i in range(50)})
        self.assertEqual(("HOLDING_LIMIT", None), change_cash(portfolio, 5))

    def test_first_deposit_creates_the_cash_holding(self):
        portfolio = new_portfolio()
        code, cash = change_cash(portfolio, 5)
        self.assertEqual(("OK", 5), (code, cash.quantity))
        self.assertIs(cash, portfolio.holdings["CASH"])

    def test_withdrawal_of_more_than_the_cash(self):
        self.assertEqual(
            ("INSUFFICIENT_CASH", None),
            change_cash(new_portfolio(CASH=("cash", 5)), -6))

    def test_withdrawal_of_all_the_cash_removes_the_holding(self):
        portfolio = new_portfolio(CASH=("cash", 5))
        self.assertEqual("OK", change_cash(portfolio, -5)[0])
        self.assertNotIn("CASH", portfolio.holdings)

    def test_partial_withdrawal_keeps_the_holding(self):
        portfolio = new_portfolio(CASH=("cash", 5))
        code, cash = change_cash(portfolio, -2)
        self.assertEqual(("OK", 3), (code, cash.quantity))
        self.assertIn("CASH", portfolio.holdings)


class SellHoldingStatements(unittest.TestCase):
    def test_symbol_not_held(self):
        self.assertEqual(
            ("NOT_HELD", None), sell_holding(new_portfolio(), "A", 1))

    def test_quantity_invalid(self):
        self.assertEqual(
            ("QUANTITY_INVALID", None),
            sell_holding(new_portfolio(A=("stock", 5)), "A", 0))

    def test_cash(self):
        self.assertEqual(
            ("USE_WITHDRAWAL", None),
            sell_holding(new_portfolio(CASH=("cash", 5)), "CASH", 1))

    def test_part_of_a_bond(self):
        self.assertEqual(
            ("BOND_WHOLE_UNITS", None),
            sell_holding(new_portfolio(A=("bond", 5)), "A", 1.5))

    def test_more_than_held(self):
        self.assertEqual(
            ("INSUFFICIENT_QUANTITY", None),
            sell_holding(new_portfolio(A=("stock", 5)), "A", 6))

    def test_all_of_a_holding(self):
        portfolio = new_portfolio(A=("stock", 5))
        code, holding = sell_holding(portfolio, "A", 5)
        self.assertEqual(("OK", 0), (code, holding.quantity))
        self.assertEqual({}, portfolio.holdings)

    def test_part_of_a_holding(self):
        portfolio = new_portfolio(A=("stock", 5))
        code, holding = sell_holding(portfolio, "A", 2)
        self.assertEqual(("OK", 3), (code, holding.quantity))
        self.assertIn("A", portfolio.holdings)


class ApplyTransactionStatements(unittest.TestCase):
    def test_no_portfolio(self):
        self.assertEqual(
            ("NO_PORTFOLIO", None),
            apply_transaction(None, {"type": "deposit", "amount": 1}))

    def test_transaction_not_a_dict(self):
        self.assertEqual(
            ("TRANSACTION_INVALID", None),
            apply_transaction(new_portfolio(), []))

    def test_type_not_text(self):
        self.assertEqual(
            ("TYPE_INVALID", None),
            apply_transaction(new_portfolio(), {"type": 3}))

    def test_type_unknown(self):
        self.assertEqual(
            ("TYPE_INVALID", None),
            apply_transaction(new_portfolio(), {"type": "gift"}))

    def test_buy_of_cash(self):
        self.assertEqual(
            ("USE_DEPOSIT", None),
            apply_transaction(new_portfolio(), {
                "type": "buy", "asset_type": "cash"}))

    def test_buy(self):
        code, holding = apply_transaction(new_portfolio(), {
            "type": "buy", "symbol": "A", "asset_type": "stock",
            "quantity": 2, "price": 3})
        self.assertEqual(("OK", 2), (code, holding.quantity))

    def test_sell(self):
        code, holding = apply_transaction(
            new_portfolio(A=("stock", 5)),
            {"type": "sell", "symbol": "A", "quantity": 2})
        self.assertEqual(("OK", 3), (code, holding.quantity))

    def test_dividend_on_an_unknown_symbol(self):
        self.assertEqual(
            ("NOT_HELD", None),
            apply_transaction(new_portfolio(), {
                "type": "dividend", "symbol": "A", "amount": 1}))

    def test_dividend_on_cash(self):
        self.assertEqual(
            ("DIVIDEND_ON_CASH", None),
            apply_transaction(new_portfolio(CASH=("cash", 5)), {
                "type": "dividend", "symbol": "CASH", "amount": 1}))

    def test_amount_not_valid(self):
        self.assertEqual(
            ("AMOUNT_INVALID", None),
            apply_transaction(new_portfolio(), {"type": "deposit"}))

    def test_dividend(self):
        code, cash = apply_transaction(
            new_portfolio(A=("stock", 5)),
            {"type": "dividend", "symbol": "A", "amount": 2})
        self.assertEqual(("OK", 2), (code, cash.quantity))

    def test_withdrawal(self):
        code, cash = apply_transaction(
            new_portfolio(CASH=("cash", 5)),
            {"type": "withdrawal", "amount": 2})
        self.assertEqual(("OK", 3), (code, cash.quantity))

    def test_deposit(self):
        code, cash = apply_transaction(
            new_portfolio(), {"type": "deposit", "amount": 2})
        self.assertEqual(("OK", 2), (code, cash.quantity))


if __name__ == "__main__":
    unittest.main()
