"""White-box tests: loop testing (user story #15).

Tool: unittest. portfolio_performance has three loops over the holdings:
the list that values each holding, the sums of cost and value, and the
loop that sets the weights and finds the best and worst. They all run once
for each holding, so one set of counts covers them. value_holding has no
loop. The standard simple-loop set is used: 0, 1, 2, m, n - 1, n and
n + 1 passes. A portfolio holds at most 50 holdings, so n = 50 and m = 25.
With 0 holdings the function refuses before the loops run. n + 1 (51)
cannot be made with the functions of the program, but a portfolio built by
hand shows that the loops have no limit of their own.

The number of passes is checked through the rows of the report. Each
holding S<i> costs i + 1 and is worth 2 * (i + 1), so its gain is 100 %,
and the holding with the largest index is the one with the most value.
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, portfolio_performance)


def holder(count):
    """Return a portfolio of `count` stocks, all priced at double cost."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for index in range(count):
        symbol = "S%02d" % index
        portfolio.holdings[symbol] = Holding(symbol, "stock", 1, index + 1.0)
        portfolio.prices[symbol] = 2.0 * (index + 1)
    return portfolio


class TestLoops(unittest.TestCase):
    def test_0_passes_is_refused(self):
        self.assertEqual(
            ("EMPTY_PORTFOLIO", None), portfolio_performance(holder(0)))

    def test_1_2_25_49_50_and_51_passes(self):
        for count in (1, 2, 25, 49, 50, 51):
            with self.subTest(count=count):
                code, report = portfolio_performance(holder(count))
                total = count * (count + 1) / 2
                self.assertEqual("OK", code)
                self.assertEqual(count, len(report["rows"]))
                self.assertEqual(total, report["cost"])
                self.assertEqual(2 * total, report["value"])
                self.assertEqual(100.0, report["gain_percent"])
                self.assertEqual("S%02d" % (count - 1),
                                 report["rows"][0]["symbol"])
                self.assertAlmostEqual(
                    100.0, sum(r["weight"] for r in report["rows"]),
                    delta=0.005 * count)

    def test_every_pass_sets_a_weight(self):
        _, report = portfolio_performance(holder(50))
        self.assertEqual(50, sum("weight" in row for row in report["rows"]))

    def test_the_best_and_worst_can_be_set_on_any_pass(self):
        """The first, a middle and the last row can be the best."""
        for position in (0, 24, 49):
            with self.subTest(position=position):
                portfolio = holder(50)
                symbol = "S%02d" % position
                portfolio.prices[symbol] = 1000.0 * (position + 1)
                _, report = portfolio_performance(portfolio)
                self.assertEqual(symbol, report["best"])

    def test_the_unpriced_list_collects_one_symbol_each_pass(self):
        portfolio = holder(50)
        portfolio.prices.clear()
        _, report = portfolio_performance(portfolio)
        self.assertEqual(
            ["S%02d" % index for index in range(50)], report["unpriced"])
        self.assertEqual((None, None), (report["best"], report["worst"]))


if __name__ == "__main__":
    unittest.main()
