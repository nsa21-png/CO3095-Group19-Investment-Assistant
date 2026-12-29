"""Black-box testing, technique: boundary value analysis.

Tool: unittest. Functions under test: is_finite_number, find_holding,
change_cash, sell_holding and apply_transaction (user story #13).
Boundaries from the specification: amounts and quantities above 0 and
rounded to 8 decimal places, an amount of at most 10 ** 12, a bond sold in
whole units, a balance or holding that is sold down to exactly 0, and the
limit of 50 holdings when the CASH holding is created.
"""

import unittest

from investment_assistant.portfolio import (
    MAX_AMOUNT, Holding, Portfolio, apply_transaction, change_cash,
    find_holding, is_finite_number, sell_holding)


def portfolio_with(count, cash=None):
    """Return a portfolio with `count` stocks and optional cash."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for index in range(count):
        portfolio.holdings["S" + str(index)] = Holding(
            "S" + str(index), "stock", 1, 1.0)
    if cash is not None:
        portfolio.holdings["CASH"] = Holding("CASH", "cash", cash, 1.0)
    return portfolio


def with_stock(quantity, asset_type="stock"):
    """Return a portfolio that holds VUSA."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    portfolio.holdings["VUSA"] = Holding("VUSA", asset_type, quantity, 10.0)
    return portfolio


class FiniteNumberBoundaries(unittest.TestCase):
    """The edge between a usable number and one that is not."""

    def test_largest_float_is_finite(self):
        self.assertTrue(is_finite_number(1.7976931348623157e308))

    def test_infinity_and_not_a_number_are_not_finite(self):
        self.assertFalse(is_finite_number(float("inf")))
        self.assertFalse(is_finite_number(float("nan")))

    def test_whole_number_just_inside_and_outside_float_range(self):
        self.assertTrue(is_finite_number(10 ** 308))
        self.assertFalse(is_finite_number(10 ** 400))

    def test_zero_and_negative_numbers_are_finite(self):
        self.assertTrue(is_finite_number(0))
        self.assertTrue(is_finite_number(-0.5))


class CashAmountBoundaries(unittest.TestCase):
    """Amounts for change_cash: rounding and the upper limit."""

    def test_zero_is_rejected(self):
        self.assertEqual(
            ("AMOUNT_INVALID", None), change_cash(portfolio_with(0), 0))

    def test_amount_that_rounds_to_zero_is_rejected(self):
        for amount in (1e-9, -1e-9, 4e-9):
            with self.subTest(amount=amount):
                self.assertEqual(
                    ("AMOUNT_INVALID", None),
                    change_cash(portfolio_with(0, 5), amount))

    def test_smallest_amount_is_accepted(self):
        code, cash = change_cash(portfolio_with(0), 1e-8)
        self.assertEqual(("OK", 1e-8), (code, cash.quantity))

    def test_largest_amount_is_accepted(self):
        code, cash = change_cash(portfolio_with(0), MAX_AMOUNT)
        self.assertEqual(("OK", MAX_AMOUNT), (code, cash.quantity))

    def test_one_more_than_the_largest_amount_is_rejected(self):
        for amount in (MAX_AMOUNT + 1, -(MAX_AMOUNT + 1)):
            with self.subTest(amount=amount):
                self.assertEqual(
                    ("AMOUNT_INVALID", None),
                    change_cash(portfolio_with(0, 5), amount))


class CashBalanceBoundaries(unittest.TestCase):
    """Taking out just under, exactly and just over the balance."""

    def test_withdraw_just_under_the_balance_leaves_a_trace(self):
        portfolio = portfolio_with(0, 100)
        code, cash = change_cash(portfolio, -99.99999999)
        self.assertEqual(("OK", 1e-8), (code, cash.quantity))
        self.assertIn("CASH", portfolio.holdings)

    def test_withdraw_exactly_the_balance_removes_the_holding(self):
        portfolio = portfolio_with(0, 100)
        code, cash = change_cash(portfolio, -100)
        self.assertEqual(("OK", 0), (code, cash.quantity))
        self.assertNotIn("CASH", portfolio.holdings)

    def test_withdraw_just_over_the_balance_is_rejected(self):
        portfolio = portfolio_with(0, 100)
        self.assertEqual(
            ("INSUFFICIENT_CASH", None), change_cash(portfolio, -100.00000001))
        self.assertEqual(100, portfolio.holdings["CASH"].quantity)

    def test_withdraw_from_no_cash_is_rejected(self):
        self.assertEqual(
            ("INSUFFICIENT_CASH", None), change_cash(portfolio_with(0), -1))


class HoldingLimitBoundaries(unittest.TestCase):
    """The CASH holding counts towards the 50 holding limit."""

    def test_49_holdings_can_take_the_cash_holding(self):
        portfolio = portfolio_with(49)
        self.assertEqual("OK", change_cash(portfolio, 10)[0])
        self.assertEqual(50, len(portfolio.holdings))

    def test_50_holdings_cannot_take_a_new_cash_holding(self):
        portfolio = portfolio_with(50)
        self.assertEqual(
            ("HOLDING_LIMIT", None), change_cash(portfolio, 10))

    def test_50_holdings_with_cash_can_take_more_cash(self):
        portfolio = portfolio_with(49, cash=5)
        self.assertEqual("OK", change_cash(portfolio, 10)[0])
        self.assertEqual(15, portfolio.holdings["CASH"].quantity)


class SellQuantityBoundaries(unittest.TestCase):
    """Selling below, at and above the quantity held (10 units)."""

    def test_zero_and_tiny_quantities_are_rejected(self):
        for quantity in (0, -1, 1e-9, 4e-9):
            with self.subTest(quantity=quantity):
                self.assertEqual(
                    ("QUANTITY_INVALID", None),
                    sell_holding(with_stock(10), "VUSA", quantity))

    def test_smallest_quantity_is_accepted(self):
        code, holding = sell_holding(with_stock(10), "VUSA", 1e-8)
        self.assertEqual(("OK", 9.99999999), (code, holding.quantity))

    def test_just_under_all_of_it_leaves_a_trace(self):
        portfolio = with_stock(10)
        code, holding = sell_holding(portfolio, "VUSA", 9.99999999)
        self.assertEqual(("OK", 1e-8), (code, holding.quantity))
        self.assertIn("VUSA", portfolio.holdings)

    def test_exactly_all_of_it_removes_the_holding(self):
        portfolio = with_stock(10)
        code, holding = sell_holding(portfolio, "VUSA", 10)
        self.assertEqual(("OK", 0), (code, holding.quantity))
        self.assertNotIn("VUSA", portfolio.holdings)

    def test_more_than_8_decimal_places_over_is_rejected(self):
        portfolio = with_stock(10)
        self.assertEqual(
            ("INSUFFICIENT_QUANTITY", None),
            sell_holding(portfolio, "VUSA", 10.00000001))
        self.assertEqual(10, portfolio.holdings["VUSA"].quantity)

    def test_a_difference_below_the_rounding_step_counts_as_all(self):
        portfolio = with_stock(10)
        code, _ = sell_holding(portfolio, "VUSA", 10.000000001)
        self.assertEqual("OK", code)
        self.assertNotIn("VUSA", portfolio.holdings)


class BondBoundaries(unittest.TestCase):
    """Bonds are sold in whole units."""

    def test_one_whole_bond_is_accepted(self):
        self.assertEqual("OK", sell_holding(
            with_stock(5, "bond"), "VUSA", 1)[0])

    def test_a_whole_number_written_as_a_float_is_accepted(self):
        self.assertEqual("OK", sell_holding(
            with_stock(5, "bond"), "VUSA", 2.0)[0])

    def test_just_over_one_bond_is_rejected(self):
        self.assertEqual(
            ("BOND_WHOLE_UNITS", None),
            sell_holding(with_stock(5, "bond"), "VUSA", 1.00000001))

    def test_half_a_bond_is_rejected(self):
        self.assertEqual(
            ("BOND_WHOLE_UNITS", None),
            sell_holding(with_stock(5, "bond"), "VUSA", 0.5))


class TransactionBoundaries(unittest.TestCase):
    """apply_transaction: the edge of a valid amount and of a name."""

    def test_deposit_of_zero_and_the_smallest_deposit(self):
        portfolio = portfolio_with(0)
        self.assertEqual(
            ("AMOUNT_INVALID", None),
            apply_transaction(portfolio, {"type": "deposit", "amount": 0}))
        code, cash = apply_transaction(
            portfolio, {"type": "deposit", "amount": 1e-8})
        self.assertEqual(("OK", 1e-8), (code, cash.quantity))

    def test_withdrawal_of_the_whole_balance(self):
        portfolio = portfolio_with(0, 50)
        code, cash = apply_transaction(
            portfolio, {"type": "withdrawal", "amount": 50})
        self.assertEqual(("OK", 0), (code, cash.quantity))

    def test_withdrawal_of_a_negative_amount_is_rejected(self):
        self.assertEqual(
            ("AMOUNT_INVALID", None),
            apply_transaction(
                portfolio_with(0, 50), {"type": "withdrawal", "amount": -1}))

    def test_one_character_and_empty_type_names(self):
        for kind in ("", "b"):
            with self.subTest(kind=kind):
                self.assertEqual(
                    ("TYPE_INVALID", None),
                    apply_transaction(portfolio_with(0), {"type": kind}))

    def test_type_name_with_spaces_and_capitals_is_accepted(self):
        code, _ = apply_transaction(
            portfolio_with(0), {"type": " DEPOSIT ", "amount": 1})
        self.assertEqual("OK", code)

    def test_dividend_amount_of_zero_and_the_smallest_amount(self):
        portfolio = with_stock(10)
        base = {"type": "dividend", "symbol": "VUSA"}
        self.assertEqual(
            ("AMOUNT_INVALID", None),
            apply_transaction(portfolio, dict(base, amount=0)))
        self.assertEqual(
            "OK", apply_transaction(portfolio, dict(base, amount=1e-8))[0])

    def test_find_holding_with_one_character_symbol(self):
        portfolio = portfolio_with(0)
        portfolio.holdings["A"] = Holding("A", "stock", 1, 1.0)
        self.assertEqual("OK", find_holding(portfolio, "A")[0])
        self.assertEqual(("NOT_HELD", None), find_holding(portfolio, ""))


if __name__ == "__main__":
    unittest.main()
