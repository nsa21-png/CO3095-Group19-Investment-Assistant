"""White-box tests: loop testing.

Tool: unittest. add_holding contains no loop of its own: it checks one
holding at a time with a fixed series of decisions. The repetition that
matters is in the code that calls it, which adds holdings one after
another until the 50 holding limit. So these tests put add_holding in a
loop and apply the standard simple-loop set to that loop: 0, 1, 2, m,
n - 1, n and n + 1 passes, with n = 50 and m = 25. For n + 1 = 51 passes the
last call must be rejected. A second loop buys the same symbol again and
again, for 1, 2 and m = 5 passes, to check the weighted average cost.
"""

import unittest

from investment_assistant.portfolio import Portfolio, add_holding


def fill(portfolio, passes):
    """Add `passes` different stocks and return the codes."""
    return [
        add_holding(portfolio, "S" + str(i), "stock", 1, 10.0)[0]
        for i in range(passes)]


class TestLoops(unittest.TestCase):
    """Simple loop tests on the calling loop."""

    def test_adding_0_1_2_25_49_and_50_holdings(self):
        """Every call is accepted. Expected: all OK."""
        for passes in (0, 1, 2, 25, 49, 50):
            with self.subTest(passes=passes):
                portfolio = Portfolio("Main", "GIA", "GBP")
                self.assertEqual(["OK"] * passes, fill(portfolio, passes))
                self.assertEqual(passes, len(portfolio.holdings))

    def test_the_51st_holding_is_rejected(self):
        """n + 1 = 51 passes. Expected: HOLDING_LIMIT on the last one."""
        portfolio = Portfolio("Main", "GIA", "GBP")
        codes = fill(portfolio, 51)
        self.assertEqual(["OK"] * 50 + ["HOLDING_LIMIT"], codes)
        self.assertEqual(50, len(portfolio.holdings))

    def test_a_full_portfolio_still_accepts_more_of_a_held_symbol(self):
        """The limit only blocks new symbols. Expected: OK."""
        portfolio = Portfolio("Main", "GIA", "GBP")
        fill(portfolio, 50)
        code, holding = add_holding(portfolio, "S0", "stock", 2, 20.0)
        self.assertEqual(("OK", 3), (code, holding.quantity))
        self.assertEqual(50, len(portfolio.holdings))

    def test_buying_the_same_symbol_1_2_and_5_times(self):
        """Buy 1 unit at 10, 20, 30 and so on. Expected: weighted average."""
        cases = [(1, 1, 10.0), (2, 2, 15.0), (5, 5, 30.0)]
        for passes, quantity, cost in cases:
            with self.subTest(passes=passes):
                portfolio = Portfolio("Main", "GIA", "GBP")
                for i in range(passes):
                    _, holding = add_holding(
                        portfolio, "VUSA", "etf", 1, 10.0 * (i + 1))
                self.assertEqual(quantity, holding.quantity)
                self.assertAlmostEqual(cost, holding.average_cost)
                self.assertEqual(1, len(portfolio.holdings))


if __name__ == "__main__":
    unittest.main()
