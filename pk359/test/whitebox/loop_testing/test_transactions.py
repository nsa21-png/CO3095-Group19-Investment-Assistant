"""White-box tests: loop testing.

Tool: unittest. is_finite_number, find_holding, change_cash, sell_holding
and apply_transaction contain no loop of their own. Each handles one
transaction with a fixed series of decisions. The repetition that matters
is in the code that calls them, which records transaction after
transaction until the 50 holding limit or until the cash or the holding
runs out. So these tests put apply_transaction in a loop and apply the
standard simple-loop set to each of three loops: 0, 1, 2, m, n - 1, n and
n + 1 passes.

Loop 1: buys of 50 different stocks, n = 50 and m = 25. The 51st buy
        must be rejected.
Loop 2: sales of one unit from a holding of 5, n = 5 and m = 3. The 6th
        sale must be rejected, because the holding has gone.
Loop 3: withdrawals of 1 from 10 of cash, n = 10 and m = 5. The 11th
        withdrawal must be rejected.
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, apply_transaction)


def buy(portfolio, passes):
    """Buy one unit of `passes` different stocks. Return the codes."""
    return [
        apply_transaction(portfolio, {
            "type": "buy", "symbol": "S" + str(i), "asset_type": "stock",
            "quantity": 1, "price": 10.0})[0]
        for i in range(passes)]


def sell(portfolio, passes):
    """Sell one unit of A `passes` times. Return the codes."""
    return [
        apply_transaction(portfolio, {
            "type": "sell", "symbol": "A", "quantity": 1})[0]
        for _ in range(passes)]


def withdraw(portfolio, passes):
    """Withdraw 1 `passes` times. Return the codes."""
    return [
        apply_transaction(portfolio, {
            "type": "withdrawal", "amount": 1})[0]
        for _ in range(passes)]


class TestBuyingLoop(unittest.TestCase):
    def test_0_1_2_25_49_and_50_buys_are_accepted(self):
        for passes in (0, 1, 2, 25, 49, 50):
            with self.subTest(passes=passes):
                portfolio = Portfolio("Main", "GIA", "GBP")
                self.assertEqual(["OK"] * passes, buy(portfolio, passes))
                self.assertEqual(passes, len(portfolio.holdings))

    def test_the_51st_buy_is_rejected(self):
        portfolio = Portfolio("Main", "GIA", "GBP")
        self.assertEqual(
            ["OK"] * 50 + ["HOLDING_LIMIT"], buy(portfolio, 51))
        self.assertEqual(50, len(portfolio.holdings))

    def test_the_cash_holding_takes_the_last_place(self):
        """49 buys, a deposit as the 50th holding, then a 51st is refused."""
        portfolio = Portfolio("Main", "GIA", "GBP")
        buy(portfolio, 49)
        self.assertEqual("OK", apply_transaction(
            portfolio, {"type": "deposit", "amount": 5})[0])
        self.assertEqual(["HOLDING_LIMIT"], [
            apply_transaction(portfolio, {
                "type": "buy", "symbol": "NEW", "asset_type": "stock",
                "quantity": 1, "price": 1})[0]])


class TestSellingLoop(unittest.TestCase):
    def holder(self):
        """Return a portfolio that holds 5 units of A."""
        portfolio = Portfolio("Main", "GIA", "GBP")
        portfolio.holdings["A"] = Holding("A", "stock", 5, 8.0)
        return portfolio

    def test_0_1_2_3_4_and_5_sales_are_accepted(self):
        for passes in (0, 1, 2, 3, 4, 5):
            with self.subTest(passes=passes):
                portfolio = self.holder()
                self.assertEqual(["OK"] * passes, sell(portfolio, passes))
                if passes < 5:
                    self.assertEqual(
                        5 - passes, portfolio.holdings["A"].quantity)
                else:
                    self.assertNotIn("A", portfolio.holdings)

    def test_the_6th_sale_is_rejected(self):
        portfolio = self.holder()
        self.assertEqual(["OK"] * 5 + ["NOT_HELD"], sell(portfolio, 6))

    def test_the_average_cost_never_changes(self):
        portfolio = self.holder()
        for _ in range(4):
            sell(portfolio, 1)
            self.assertEqual(8.0, portfolio.holdings.get(
                "A", Holding("A", "stock", 1, 8.0)).average_cost)


class TestWithdrawalLoop(unittest.TestCase):
    def cash(self):
        """Return a portfolio with 10 of cash."""
        portfolio = Portfolio("Main", "GIA", "GBP")
        portfolio.holdings["CASH"] = Holding("CASH", "cash", 10, 1.0)
        return portfolio

    def test_0_1_2_5_9_and_10_withdrawals_are_accepted(self):
        for passes in (0, 1, 2, 5, 9, 10):
            with self.subTest(passes=passes):
                portfolio = self.cash()
                self.assertEqual(["OK"] * passes, withdraw(portfolio, passes))
                if passes < 10:
                    self.assertEqual(
                        10 - passes, portfolio.holdings["CASH"].quantity)
                else:
                    self.assertEqual({}, portfolio.holdings)

    def test_the_11th_withdrawal_is_rejected(self):
        portfolio = self.cash()
        self.assertEqual(
            ["OK"] * 10 + ["INSUFFICIENT_CASH"], withdraw(portfolio, 11))

    def test_ten_deposits_of_a_tenth_add_up_to_one(self):
        """Rounding to 8 places stops the floating point error building up."""
        portfolio = Portfolio("Main", "GIA", "GBP")
        for _ in range(10):
            apply_transaction(portfolio, {"type": "deposit", "amount": 0.1})
        self.assertEqual(1.0, portfolio.holdings["CASH"].quantity)
        self.assertEqual("OK", apply_transaction(
            portfolio, {"type": "withdrawal", "amount": 1})[0])
        self.assertEqual({}, portfolio.holdings)


if __name__ == "__main__":
    unittest.main()
