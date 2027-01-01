"""White-box tests: condition testing (user story #17).

Tool: unittest. In every decision (an if or elif) each condition, that is
each part joined by "or" or "and", is made true and false at least once on
its own, as well as the whole decision. A script (condcov.py in the team
tools) that records the outcome of each condition in the three functions
was used to check this; it counts 26 conditions and decisions in the
three functions and reports 0 with a gap.

parse_targets_text
  C1  not isinstance(text, str)          T: None            F: a string
  C2  not text.strip()                   T: blank           F: text
  C3  match is None                      T: "stock"         F: "stock=100"
  C4  name in targets                    T: a type twice    F: new type
check_targets
  C5  not isinstance(targets, dict)      T: a list          F: a dict
  C6  not targets                        T: {}              F: {"cash": 100}
  C7  key not in ASSET_TYPES             T: "gold"          F: "cash"
  C8  key in clean                       T: "cash" twice    F: new key
  C9  not is_finite_number(value)        T: "5"             F: 5
  C10 value < 0                          T: -1              F: 5
  C11 value > 100                        T: 101             F: 5
  C12 the total is off by more than 0.05 T: 90              F: 100
detect_imbalance
  C13 portfolio is None                  T: None            F: a portfolio
  C14 the code of check_targets is not OK  T: {}            F: valid
  C15 not is_finite_number(tolerance)    T: "5"             F: 5
  C16 tolerance < 0                      T: -1              F: 5
  C17 tolerance > MAX_TOLERANCE          T: 51              F: 5
  C18 the code of the valuation is not OK  T: no holdings   F: holdings
  C19 the value is 0 or less             T: 0               F: 1000
  C20 the difference is over the gap     T: over            F: under or ok
  C21 the difference is under the gap    T: under           F: ok
  C22 the status is not ok               T: over or under   F: ok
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


HELD = (("A", "etf", 50, 10.0), ("B", "bond", 30, 10.0),
        ("CASH", "cash", 200, None))


def codes(function, *arguments):
    """Return the code that a function gives."""
    return function(*arguments)[0]


class ParseTargetsTextConditions(unittest.TestCase):
    def test_c1_true(self):
        self.assertEqual("TARGETS_TEXT_INVALID",
                         codes(parse_targets_text, None))

    def test_c1_false_c2_true(self):
        self.assertEqual("TARGETS_TEXT_INVALID",
                         codes(parse_targets_text, "  "))

    def test_c2_false(self):
        self.assertEqual("OK", codes(parse_targets_text, "cash=100"))

    def test_c3_true(self):
        self.assertEqual("TARGETS_TEXT_INVALID",
                         codes(parse_targets_text, "cash"))

    def test_c3_false_c4_false(self):
        self.assertEqual("OK", codes(parse_targets_text, "cash=50,etf=50"))

    def test_c4_true(self):
        self.assertEqual("TARGETS_DUPLICATE",
                         codes(parse_targets_text, "cash=50,cash=50"))


class CheckTargetsConditions(unittest.TestCase):
    def test_c5_true(self):
        self.assertEqual("TARGETS_INVALID", codes(check_targets, ["cash"]))

    def test_c5_false_c6_true(self):
        self.assertEqual("TARGETS_INVALID", codes(check_targets, {}))

    def test_c6_false(self):
        self.assertEqual("OK", codes(check_targets, {"cash": 100}))

    def test_c7_true(self):
        self.assertEqual("TARGET_TYPE_INVALID",
                         codes(check_targets, {"gold": 100}))

    def test_c7_true_for_a_key_that_is_not_text(self):
        self.assertEqual("TARGET_TYPE_INVALID",
                         codes(check_targets, {7: 100}))

    def test_c7_false_c8_false(self):
        self.assertEqual("OK", codes(check_targets, {"cash": 60, "etf": 40}))

    def test_c8_true(self):
        self.assertEqual("TARGETS_DUPLICATE",
                         codes(check_targets, {"cash": 60, " Cash": 40}))

    def test_c9_true(self):
        self.assertEqual("TARGET_VALUE_INVALID",
                         codes(check_targets, {"cash": "100"}))

    def test_c9_false_c10_true(self):
        self.assertEqual("TARGET_VALUE_INVALID",
                         codes(check_targets, {"cash": -1, "etf": 101}))

    def test_c10_false_c11_true(self):
        self.assertEqual("TARGET_VALUE_INVALID",
                         codes(check_targets, {"cash": 101}))

    def test_c11_false_c12_false(self):
        self.assertEqual("OK", codes(check_targets, {"cash": 100}))

    def test_c12_true(self):
        self.assertEqual("TARGETS_SUM_INVALID",
                         codes(check_targets, {"cash": 90}))


class DetectImbalanceConditions(unittest.TestCase):
    def test_c13_true(self):
        self.assertEqual("NO_PORTFOLIO",
                         codes(detect_imbalance, None, {"etf": 100}))

    def test_c13_false_c14_true(self):
        self.assertEqual("TARGETS_INVALID",
                         codes(detect_imbalance, make(*HELD), {}))

    def test_c14_false_c15_false_c16_false_c17_false(self):
        self.assertEqual("OK", codes(
            detect_imbalance, make(*HELD), {"etf": 100}, 5))

    def test_c15_true(self):
        self.assertEqual("TOLERANCE_INVALID", codes(
            detect_imbalance, make(*HELD), {"etf": 100}, "5"))

    def test_c16_true(self):
        self.assertEqual("TOLERANCE_INVALID", codes(
            detect_imbalance, make(*HELD), {"etf": 100}, -1))

    def test_c17_true(self):
        self.assertEqual("TOLERANCE_INVALID", codes(
            detect_imbalance, make(*HELD), {"etf": 100}, 51))

    def test_c18_true(self):
        self.assertEqual("EMPTY_PORTFOLIO", codes(
            detect_imbalance, make(), {"etf": 100}))

    def test_c18_false_c19_true(self):
        self.assertEqual("ZERO_VALUE", codes(
            detect_imbalance, make(("A", "etf", 0, 10)), {"etf": 100}))

    def test_c19_false(self):
        self.assertEqual("OK", codes(
            detect_imbalance, make(*HELD), {"etf": 100}))

    def test_c20_true_c21_not_tried(self):
        report = detect_imbalance(
            make(*HELD), {"etf": 30, "bond": 35, "cash": 35})[1]
        self.assertIn("over", [row["status"] for row in report["rows"]])

    def test_c20_false_c21_true(self):
        report = detect_imbalance(
            make(*HELD), {"etf": 70, "bond": 20, "cash": 10})[1]
        self.assertIn("under", [row["status"] for row in report["rows"]])

    def test_c21_false_c22_false(self):
        report = detect_imbalance(
            make(*HELD), {"etf": 50, "bond": 30, "cash": 20})[1]
        self.assertEqual({"ok"}, {row["status"] for row in report["rows"]})

    def test_c22_true(self):
        report = detect_imbalance(
            make(*HELD), {"etf": 20, "bond": 40, "cash": 40})[1]
        self.assertTrue(report["imbalanced"])


if __name__ == "__main__":
    unittest.main()
