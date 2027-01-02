"""White-box tests: condition testing (user story #18).

Tool: unittest. In every decision (an if) each condition, that is each
part joined by "or", is made true and false at least once on its own, as
well as the whole decision. A script (condcov.py in the team tools) that
records the outcome of each condition in suggest_rebalancing was used to
check this; it counts 9 conditions and decisions in the function (the 7
conditions below and the 2 whole decisions that join more than one) and
reports 0 with a gap. (The conditions inside detect_imbalance, which
suggest_rebalancing calls, are tested in the story 17 file.)

  C1  the code is not OK                 T: None portfolio  F: a portfolio
  C2  not is_finite_number(min_trade)    T: "5"             F: 5
  C3  min_trade < 0                      T: -1              F: 5
  C4  min_trade > MAX_AMOUNT             T: MAX_AMOUNT + 1  F: 5
  C5  the status of the row is "ok"      T: bond            F: stock
  C6  amount == 0                        T: rounds to 0     F: 100
  C7  abs(amount) < min_trade            T: 100 < 500       F: 100 < 50

C2, C3 and C4 are joined by "or", so C3 is only tried when C2 is false and
C4 when C2 and C3 are both false. C7 is only tried when C6 is false.
"""

import unittest

from investment_assistant.portfolio import (
    MAX_AMOUNT, Holding, Portfolio, suggest_rebalancing)


def make(*rows):
    """Return a portfolio. A row is (symbol, type, quantity, price)."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol, asset_type, quantity, price in rows:
        portfolio.holdings[symbol] = Holding(
            symbol, asset_type, quantity, 1.0)
        if price is not None:
            portfolio.prices[symbol] = price
    return portfolio


def main_portfolio():
    """Stock 600, bond 300 and cash 100 (1,000 in all)."""
    return make(("AAA", "stock", 6, 100), ("BBB", "bond", 3, 100),
                ("CASH", "cash", 100, None))


TARGETS = {"stock": 50, "bond": 30, "cash": 20}


class ConditionTests(unittest.TestCase):
    """Each condition true and false."""

    def test_c1_true_the_code_is_not_ok(self):
        self.assertEqual(("NO_PORTFOLIO", None),
                         suggest_rebalancing(None, TARGETS))

    def test_c1_false_the_code_is_ok(self):
        self.assertEqual(
            "OK", suggest_rebalancing(main_portfolio(), TARGETS)[0])

    def test_c2_true_the_smallest_trade_is_not_a_finite_number(self):
        for value in ("5", None, True, float("inf"), float("nan")):
            with self.subTest(value=value):
                self.assertEqual(
                    ("MIN_TRADE_INVALID", None),
                    suggest_rebalancing(main_portfolio(), TARGETS, 0, value))

    def test_c2_false_the_smallest_trade_is_a_finite_number(self):
        self.assertEqual(
            "OK", suggest_rebalancing(main_portfolio(), TARGETS, 0, 5)[0])

    def test_c3_true_the_smallest_trade_is_below_zero(self):
        self.assertEqual(
            ("MIN_TRADE_INVALID", None),
            suggest_rebalancing(main_portfolio(), TARGETS, 0, -0.01))

    def test_c3_false_the_smallest_trade_is_zero_or_more(self):
        self.assertEqual(
            "OK", suggest_rebalancing(main_portfolio(), TARGETS, 0, 0)[0])

    def test_c4_true_the_smallest_trade_is_above_the_limit(self):
        self.assertEqual(
            ("MIN_TRADE_INVALID", None),
            suggest_rebalancing(
                main_portfolio(), TARGETS, 0, MAX_AMOUNT + 1))

    def test_c4_false_the_smallest_trade_is_at_the_limit(self):
        self.assertEqual(
            "OK",
            suggest_rebalancing(main_portfolio(), TARGETS, 0, MAX_AMOUNT)[0])

    def test_c5_true_the_row_is_on_target(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS)
        self.assertNotIn("bond", [t["asset_type"] for t in report["trades"]])

    def test_c5_false_the_row_is_off_target(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS)
        self.assertIn("stock", [t["asset_type"] for t in report["trades"]])

    def test_c6_true_the_amount_is_nothing(self):
        _, report = suggest_rebalancing(
            make(("AAA", "stock", 1, 0.5)), {"stock": 99.99, "cash": 0.01})
        self.assertEqual([], report["trades"])

    def test_c6_false_the_amount_is_not_nothing(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS)
        self.assertEqual(100.0, report["trades"][0]["amount"])

    def test_c7_true_the_amount_is_below_the_smallest_trade(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS, 0, 500)
        self.assertEqual([], report["trades"])

    def test_c7_false_the_amount_is_not_below_the_smallest_trade(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS, 0, 50)
        self.assertEqual(2, len(report["trades"]))

    def test_each_decision_as_a_whole(self):
        # decision 2 (C2 or C3 or C4) true by each condition alone, false
        # when all are false; decision 6 (C6 or C7) the same
        cases = [("x", True), (-1, True), (10 ** 13, True), (1, False)]
        for value, refused in cases:
            with self.subTest(value=value):
                code = suggest_rebalancing(
                    main_portfolio(), TARGETS, 0, value)[0]
                self.assertEqual(refused, code == "MIN_TRADE_INVALID")
        for smallest, kept in [(0, 2), (500, 0)]:
            with self.subTest(smallest=smallest):
                _, report = suggest_rebalancing(
                    main_portfolio(), TARGETS, 0, smallest)
                self.assertEqual(kept, len(report["trades"]))


if __name__ == "__main__":
    unittest.main()
