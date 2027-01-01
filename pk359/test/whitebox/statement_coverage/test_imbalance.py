"""White-box tests: statement coverage (user story #17).

Tool: unittest, with coverage.py to measure. Functions under test:
parse_targets_text, check_targets and detect_imbalance. Each test runs one
path through the code, and together they run every statement of the three
functions (coverage.py reports 0 missed lines for them).

parse_targets_text
  S1  text is not text or is blank           return TARGETS_TEXT_INVALID
  S2  a piece does not fit                   return TARGETS_TEXT_INVALID
  S3  a type comes twice                     return TARGETS_DUPLICATE
  S4  every piece is stored                  return OK
check_targets
  S5  targets is not a dict, or is empty     return TARGETS_INVALID
  S6  a key is not an asset type             return TARGET_TYPE_INVALID
  S7  two keys for one type                  return TARGETS_DUPLICATE
  S8  a value is not valid                   return TARGET_VALUE_INVALID
  S9  the total is not 100                   return TARGETS_SUM_INVALID
  S10 everything is right                    return OK
detect_imbalance
  S11 portfolio is None                      return NO_PORTFOLIO
  S12 the targets are not valid              return the code
  S13 the gap is not valid                   return TOLERANCE_INVALID
  S14 the portfolio has no holdings          return EMPTY_PORTFOLIO
  S15 the holdings are worth nothing         return ZERO_VALUE
  S16 a type over, a type under, a type ok   build the rows and the report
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


class ParseTargetsTextStatements(unittest.TestCase):
    def test_s1_text_that_is_not_text(self):
        self.assertEqual(("TARGETS_TEXT_INVALID", None),
                         parse_targets_text(None))

    def test_s1_blank_text(self):
        self.assertEqual(("TARGETS_TEXT_INVALID", None),
                         parse_targets_text("   "))

    def test_s2_a_piece_that_does_not_fit(self):
        self.assertEqual(("TARGETS_TEXT_INVALID", None),
                         parse_targets_text("stock=60, bond"))

    def test_s3_a_type_twice(self):
        self.assertEqual(("TARGETS_DUPLICATE", None),
                         parse_targets_text("stock=60, STOCK=40"))

    def test_s4_every_piece_is_stored(self):
        self.assertEqual(("OK", {"stock": 60.0, "bond": 40.0}),
                         parse_targets_text("stock=60, Bond:40%"))


class CheckTargetsStatements(unittest.TestCase):
    def test_s5_not_a_dict(self):
        self.assertEqual(("TARGETS_INVALID", None), check_targets(None))

    def test_s5_an_empty_dict(self):
        self.assertEqual(("TARGETS_INVALID", None), check_targets({}))

    def test_s6_a_key_that_is_not_an_asset_type(self):
        self.assertEqual(("TARGET_TYPE_INVALID", None),
                         check_targets({"gold": 100}))

    def test_s6_a_key_that_is_not_text(self):
        self.assertEqual(("TARGET_TYPE_INVALID", None),
                         check_targets({5: 100}))

    def test_s7_two_keys_for_one_type(self):
        self.assertEqual(("TARGETS_DUPLICATE", None),
                         check_targets({"stock": 50, "Stock": 50}))

    def test_s8_a_value_that_is_not_valid(self):
        self.assertEqual(("TARGET_VALUE_INVALID", None),
                         check_targets({"stock": "100"}))

    def test_s8_a_value_above_100(self):
        self.assertEqual(("TARGET_VALUE_INVALID", None),
                         check_targets({"stock": 101}))

    def test_s9_a_total_that_is_not_100(self):
        self.assertEqual(("TARGETS_SUM_INVALID", None),
                         check_targets({"stock": 50, "cash": 40}))

    def test_s10_everything_is_right(self):
        self.assertEqual(("OK", {"stock": 70.0, "cash": 30.0}),
                         check_targets({" Stock": 70, "cash": 30}))


class DetectImbalanceStatements(unittest.TestCase):
    def test_s11_no_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", None),
                         detect_imbalance(None, {"stock": 100}))

    def test_s12_targets_that_are_not_valid(self):
        self.assertEqual(("TARGETS_SUM_INVALID", None),
                         detect_imbalance(make(("A", "stock", 1, 5)),
                                          {"stock": 90}))

    def test_s13_a_gap_that_is_not_valid(self):
        self.assertEqual(("TOLERANCE_INVALID", None),
                         detect_imbalance(make(("A", "stock", 1, 5)),
                                          {"stock": 100}, 51))

    def test_s14_no_holdings(self):
        self.assertEqual(("EMPTY_PORTFOLIO", None),
                         detect_imbalance(make(), {"stock": 100}))

    def test_s15_holdings_worth_nothing(self):
        self.assertEqual(("ZERO_VALUE", None),
                         detect_imbalance(make(("A", "stock", 0, 5)),
                                          {"stock": 100}))

    def test_s16_the_rows_and_the_report(self):
        portfolio = make(("A", "etf", 50, 10.0), ("B", "bond", 30, 10.0),
                         ("CASH", "cash", 200, None))
        code, report = detect_imbalance(
            portfolio, {"etf": 30, "bond": 50, "cash": 20})
        self.assertEqual("OK", code)
        self.assertEqual(
            [("bond", "under"), ("etf", "over"), ("cash", "ok")],
            [(row["asset_type"], row["status"]) for row in report["rows"]])
        self.assertEqual(1000.0, report["value"])
        self.assertEqual(5.0, report["tolerance"])
        self.assertEqual("GBP", report["currency"])
        self.assertTrue(report["imbalanced"])
        self.assertEqual(["bond", "etf"], report["off_target"])
        self.assertEqual("bond", report["largest_gap_type"])
        self.assertEqual(20.0, report["largest_gap"])
        self.assertEqual([], report["unpriced"])


if __name__ == "__main__":
    unittest.main()
