"""White-box tests: branch coverage (user story #17).

Tool: unittest, with coverage.py (--branch) to measure. Functions under
test: parse_targets_text, check_targets and detect_imbalance. Every
decision, including the loops, is made true and false at least once. Each
case below is one test (coverage.py reports 0 missed branches).

parse_targets_text
  D1  the text is not text, or is blank        T: A1   F: A2
  D2  (loop) there is another piece            T: A2   F: A5
  D3  the piece does not fit                   T: A2   F: A3
  D4  the type is already stored               T: A3   F: A4
check_targets
  D5  not a dict, or empty                     T: B1   F: B2
  D6  (loop) there is another key              T: B2   F: B9
  D7  the key is not an asset type             T: B2   F: B3
  D8  the type is already stored               T: B3   F: B4
  D9  the value is not valid                   T: B4   F: B5
  D10 the total is not 100                     T: B6   F: B9
detect_imbalance
  D11 the portfolio is None                    T: C1   F: C2
  D12 the targets are not valid                T: C2   F: C3
  D13 the gap is not valid                     T: C3   F: C4
  D14 the portfolio cannot be valued           T: C4   F: C5
  D15 the value is 0                           T: C5   F: C6
  D16 (loop) there is another holding          T: C6   F: C6
  D17 (loop) there is another type             T: C6   F: C6
  D18 the difference is over the gap           T: C6   F: C7
  D19 the difference is under the gap          T: C7   F: C8
  D20 the status is not ok                     T: C6   F: C8
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, check_targets, detect_imbalance,
    parse_targets_text)


def make(*rows):
    """Return a portfolio. A row is (symbol, type, quantity, price)."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol, asset_type, quantity, price in rows:
        portfolio.holdings[symbol] = Holding(
            symbol, asset_type, quantity, 1.0)
        if price is not None:
            portfolio.prices[symbol] = price
    return portfolio


class ParseTargetsTextBranches(unittest.TestCase):
    def test_a1_d1_true_not_text(self):
        self.assertEqual("TARGETS_TEXT_INVALID",
                         parse_targets_text(3)[0])

    def test_a1_d1_true_blank(self):
        self.assertEqual("TARGETS_TEXT_INVALID",
                         parse_targets_text(" ")[0])

    def test_a2_d1_false_d3_true_no_match(self):
        self.assertEqual("TARGETS_TEXT_INVALID",
                         parse_targets_text("stock=")[0])

    def test_a3_d3_false_d4_true_a_type_twice(self):
        self.assertEqual("TARGETS_DUPLICATE",
                         parse_targets_text("cash=10,cash=90")[0])

    def test_a4_d4_false_and_d2_true_two_pieces(self):
        self.assertEqual(("OK", {"cash": 10.0, "bond": 90.0}),
                         parse_targets_text("cash=10,bond=90"))

    def test_a5_d2_false_the_loop_ends(self):
        self.assertEqual(("OK", {"etf": 100.0}),
                         parse_targets_text("etf=100"))


class CheckTargetsBranches(unittest.TestCase):
    def test_b1_d5_true_not_a_dict(self):
        self.assertEqual("TARGETS_INVALID", check_targets([1])[0])

    def test_b1_d5_true_empty(self):
        self.assertEqual("TARGETS_INVALID", check_targets({})[0])

    def test_b2_d5_false_d7_true_unknown_type(self):
        self.assertEqual("TARGET_TYPE_INVALID",
                         check_targets({"gold": 100})[0])

    def test_b3_d7_false_d8_true_repeated_type(self):
        self.assertEqual("TARGETS_DUPLICATE",
                         check_targets({"cash": 50, "CASH": 50})[0])

    def test_b4_d8_false_d9_true_bad_value(self):
        self.assertEqual("TARGET_VALUE_INVALID",
                         check_targets({"cash": None})[0])

    def test_b5_d9_false_d6_true_next_key(self):
        self.assertEqual("OK",
                         check_targets({"cash": 50, "bond": 50})[0])

    def test_b6_d10_true_total_not_100(self):
        self.assertEqual("TARGETS_SUM_INVALID",
                         check_targets({"cash": 10})[0])

    def test_b9_d6_false_d10_false_the_loop_ends_ok(self):
        self.assertEqual(("OK", {"cash": 100.0}),
                         check_targets({"cash": 100}))


class DetectImbalanceBranches(unittest.TestCase):
    def setUp(self):
        self.portfolio = make(("A", "etf", 50, 10.0),
                              ("B", "bond", 30, 10.0),
                              ("CASH", "cash", 200, None))

    def test_c1_d11_true_no_portfolio(self):
        self.assertEqual("NO_PORTFOLIO",
                         detect_imbalance(None, {"etf": 100})[0])

    def test_c2_d11_false_d12_true_bad_targets(self):
        self.assertEqual("TARGETS_INVALID",
                         detect_imbalance(self.portfolio, None)[0])

    def test_c3_d12_false_d13_true_bad_gap(self):
        self.assertEqual("TOLERANCE_INVALID", detect_imbalance(
            self.portfolio, {"etf": 100}, -1)[0])

    def test_c4_d13_false_d14_true_cannot_be_valued(self):
        self.assertEqual("EMPTY_PORTFOLIO",
                         detect_imbalance(make(), {"etf": 100})[0])

    def test_c5_d14_false_d15_true_worth_nothing(self):
        self.assertEqual("ZERO_VALUE", detect_imbalance(
            make(("A", "etf", 0, 10)), {"etf": 100})[0])

    def test_c6_d15_false_the_loops_run(self):
        code, report = detect_imbalance(
            self.portfolio, {"etf": 50, "bond": 30, "cash": 20})
        self.assertEqual("OK", code)
        self.assertEqual(3, len(report["rows"]))

    def test_c6_d16_d17_the_loops_end(self):
        code, report = detect_imbalance(make(("A", "etf", 1, 10)),
                                        {"etf": 100})
        self.assertEqual(1, len(report["rows"]))

    def test_c6_d18_true_over(self):
        report = detect_imbalance(
            self.portfolio, {"etf": 30, "bond": 35, "cash": 35})[1]
        self.assertEqual("over", report["rows"][0]["status"])

    def test_c7_d18_false_d19_true_under(self):
        report = detect_imbalance(
            self.portfolio, {"etf": 70, "bond": 20, "cash": 10})[1]
        status = {row["asset_type"]: row["status"] for row in report["rows"]}
        self.assertEqual("under", status["etf"])

    def test_c8_d19_false_d20_false_ok(self):
        report = detect_imbalance(
            self.portfolio, {"etf": 50, "bond": 30, "cash": 20})[1]
        self.assertEqual({"ok"}, {row["status"] for row in report["rows"]})
        self.assertEqual([], report["off_target"])

    def test_c6_d20_true_not_ok(self):
        report = detect_imbalance(
            self.portfolio, {"etf": 20, "bond": 40, "cash": 40})[1]
        self.assertEqual(["bond", "cash", "etf"], report["off_target"])


if __name__ == "__main__":
    unittest.main()
