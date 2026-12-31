"""White-box tests: loop testing.

Tool: unittest. create_portfolio has one simple loop: the set built from
the existing portfolio names, which runs once for each portfolio already
held, to check for a repeated name. The limit check comes first, so the
loop never runs for 10 or more portfolios: its most passes is n = 9.

The standard simple-loop set is tested: 0, 1, 2, m, n - 1, n and n + 1
passes, with m = 5. For n + 1 = 10 the function stops before the loop.
A repeated name is also placed first, in the middle and last in the loop,
because the loop checks all names at once.
"""

import unittest

from investment_assistant.portfolio import Portfolio, create_portfolio


def existing(count):
    """Return count portfolios, named P0, P1 and so on."""
    return {
        "P" + str(i): Portfolio("P" + str(i), "GIA", "GBP")
        for i in range(count)
    }


class TestLoop(unittest.TestCase):
    """Simple loop tests."""

    def test_passes_0_1_2_m_n_minus_1_and_n(self):
        """0, 1, 2, 5, 8 and 9 existing portfolios. Expected: OK."""
        for passes in (0, 1, 2, 5, 8, 9):
            with self.subTest(passes=passes):
                portfolios = existing(passes)
                code, portfolio = create_portfolio(
                    portfolios, "Main", "GIA", "GBP", 30)
                self.assertEqual("OK", code)
                self.assertEqual(passes + 1, len(portfolios))
                self.assertIs(portfolios["Main"], portfolio)

    def test_n_plus_1_passes_never_reach_the_loop(self):
        """10 existing portfolios. Expected: PORTFOLIO_LIMIT."""
        portfolios = existing(10)
        result = create_portfolio(portfolios, "Main", "GIA", "GBP", 30)
        self.assertEqual(("PORTFOLIO_LIMIT", None), result)
        self.assertEqual(10, len(portfolios))

    def test_repeated_name_found_whatever_its_place_in_the_loop(self):
        """First, middle and last of 9 names. Expected: DUPLICATE_NAME."""
        for position in (0, 4, 8):
            with self.subTest(position=position):
                portfolios = existing(9)
                result = create_portfolio(
                    portfolios, "p" + str(position), "GIA", "GBP", 30)
                self.assertEqual(("DUPLICATE_NAME", None), result)
                self.assertEqual(9, len(portfolios))


if __name__ == "__main__":
    unittest.main()
