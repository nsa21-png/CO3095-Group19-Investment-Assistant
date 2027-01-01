"""Black-box tests: boundary value analysis (user story #17).

Tool: unittest. The tests try the values on each side of every limit of
parse_targets_text, check_targets and detect_imbalance, and the value on
the limit itself:
  a target value     from 0 to 100     -0.01, 0, 0.01, 99.99, 100, 100.01
  the targets total  100 give or take  99.94, 99.95, 100, 100.05, 100.06
                     0.05
  the allowed gap    from 0 to 50      -0.01, 0, 0.01, 49.99, 50, 50.01
  a gap in a row     the same as the   gap = allowed gap is ok, 0.01 more
                     allowed gap       is over or under
  the pieces of text 1 piece, 2 pieces and 6 pieces (one for each type)
  the value          0 is not a value (ZERO_VALUE), 0.01 is
"""

import math
import unittest

from investment_assistant.portfolio import (
    ASSET_TYPES, Holding, Portfolio, check_targets, detect_imbalance,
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


def row_of(report, asset_type):
    """Return the row of one type in a report."""
    return [row for row in report["rows"]
            if row["asset_type"] == asset_type][0]


def status_of(report, asset_type):
    """Return the status of one type in a report."""
    return row_of(report, asset_type)["status"]


class TargetValueBoundaries(unittest.TestCase):
    """A target is a number from 0 to 100."""

    def test_values_on_and_next_to_the_lower_limit(self):
        for value, code in [(-0.01, "TARGET_VALUE_INVALID"), (0, "OK"),
                            (0.01, "OK")]:
            with self.subTest(value=value):
                targets = {"stock": value, "cash": 100 - value}
                self.assertEqual(code, check_targets(targets)[0])

    def test_values_on_and_next_to_the_upper_limit(self):
        for value, code in [(99.99, "OK"), (100, "OK"),
                            (100.01, "TARGET_VALUE_INVALID")]:
            with self.subTest(value=value):
                self.assertEqual(code, check_targets({"stock": value})[0])

    def test_the_limits_are_kept_as_floats(self):
        code, clean = check_targets({"stock": 0, "cash": 100})
        self.assertEqual(("OK", {"stock": 0.0, "cash": 100.0}), (code, clean))
        self.assertIsInstance(clean["cash"], float)

    def test_a_value_that_is_not_finite_is_refused(self):
        for value in (math.inf, -math.inf, math.nan):
            with self.subTest(value=value):
                self.assertEqual(
                    "TARGET_VALUE_INVALID",
                    check_targets({"stock": value, "cash": 50})[0])


class TargetTotalBoundaries(unittest.TestCase):
    """The targets must add up to 100, give or take 0.05."""

    def test_totals_on_and_next_to_the_limits(self):
        for other, code in [(49.94, "TARGETS_SUM_INVALID"),
                            (49.95, "OK"), (50, "OK"), (50.05, "OK"),
                            (50.06, "TARGETS_SUM_INVALID")]:
            with self.subTest(total=50 + other):
                targets = {"stock": 50, "cash": other}
                self.assertEqual(code, check_targets(targets)[0])

    def test_one_type_can_hold_the_whole_100(self):
        self.assertEqual(("OK", {"bond": 100.0}),
                         check_targets({"bond": 100}))

    def test_a_total_of_0_is_refused(self):
        self.assertEqual("TARGETS_SUM_INVALID",
                         check_targets({"stock": 0})[0])

    def test_three_thirds_add_up(self):
        targets = {"stock": 33.33, "bond": 33.33, "cash": 33.33}
        self.assertEqual("OK", check_targets(targets)[0])


class TargetSizeBoundaries(unittest.TestCase):
    """The number of targets goes from 1 to one for each asset type."""

    def test_an_empty_dict_and_one_target(self):
        self.assertEqual("TARGETS_INVALID", check_targets({})[0])
        self.assertEqual("OK", check_targets({"etf": 100})[0])

    def test_one_target_for_every_type(self):
        share = 100 / len(ASSET_TYPES)
        targets = {name: share for name in ASSET_TYPES}
        code, clean = check_targets(targets)
        self.assertEqual("OK", code)
        self.assertEqual(set(ASSET_TYPES), set(clean))

    def test_a_seventh_key_has_to_repeat_a_type(self):
        targets = {name: 100 / len(ASSET_TYPES) for name in ASSET_TYPES}
        targets["STOCK"] = 0
        self.assertEqual("TARGETS_DUPLICATE", check_targets(targets)[0])


class TextBoundaries(unittest.TestCase):
    """The text has from 1 to 6 pieces."""

    def test_one_piece(self):
        self.assertEqual(("OK", {"stock": 100.0}),
                         parse_targets_text("stock=100"))

    def test_two_pieces(self):
        self.assertEqual(("OK", {"stock": 60.0, "cash": 40.0}),
                         parse_targets_text("stock=60,cash=40"))

    def test_six_pieces_one_for_each_type(self):
        text = ", ".join(f"{name}=10" for name in ASSET_TYPES)
        code, targets = parse_targets_text(text)
        self.assertEqual("OK", code)
        self.assertEqual(list(ASSET_TYPES), list(targets))

    def test_an_empty_text_and_a_single_space(self):
        self.assertEqual(("TARGETS_TEXT_INVALID", None),
                         parse_targets_text(""))
        self.assertEqual(("TARGETS_TEXT_INVALID", None),
                         parse_targets_text(" "))

    def test_a_trailing_comma_leaves_an_empty_piece(self):
        self.assertEqual(("TARGETS_TEXT_INVALID", None),
                         parse_targets_text("stock=100,"))

    def test_digits_on_the_limit_of_the_pattern(self):
        self.assertEqual(("OK", {"stock": 0.0}),
                         parse_targets_text("stock=0"))
        self.assertEqual(("OK", {"stock": 0.5}),
                         parse_targets_text("stock=0.5"))
        self.assertEqual(("TARGETS_TEXT_INVALID", None),
                         parse_targets_text("stock=.5"))
        self.assertEqual(("TARGETS_TEXT_INVALID", None),
                         parse_targets_text("stock=5."))


class AllowedGapBoundaries(unittest.TestCase):
    """The allowed gap is a number from 0 to 50."""

    def setUp(self):
        self.portfolio = make(("A", "stock", 50, 1), ("B", "cash", 50, 1))
        self.targets = {"stock": 50, "cash": 50}

    def test_values_on_and_next_to_the_lower_limit(self):
        for gap, code in [(-0.01, "TOLERANCE_INVALID"), (0, "OK"),
                          (0.01, "OK")]:
            with self.subTest(gap=gap):
                self.assertEqual(code, detect_imbalance(
                    self.portfolio, self.targets, gap)[0])

    def test_values_on_and_next_to_the_upper_limit(self):
        for gap, code in [(49.99, "OK"), (50, "OK"),
                          (50.01, "TOLERANCE_INVALID")]:
            with self.subTest(gap=gap):
                self.assertEqual(code, detect_imbalance(
                    self.portfolio, self.targets, gap)[0])

    def test_the_gap_is_reported_as_a_float(self):
        code, report = detect_imbalance(self.portfolio, self.targets, 0)
        self.assertEqual(0.0, report["tolerance"])
        self.assertIsInstance(report["tolerance"], float)

    def test_a_gap_that_is_not_finite_is_refused(self):
        for gap in (math.inf, math.nan):
            with self.subTest(gap=gap):
                self.assertEqual("TOLERANCE_INVALID", detect_imbalance(
                    self.portfolio, self.targets, gap)[0])

    def test_the_gap_is_5_when_none_is_given(self):
        self.assertEqual(5.0, detect_imbalance(
            self.portfolio, self.targets)[1]["tolerance"])


class GapInARowBoundaries(unittest.TestCase):
    """A type is flagged only when its gap is more than the allowed gap."""

    def test_a_gap_equal_to_the_allowed_gap_is_ok(self):
        portfolio = make(("A", "etf", 500, 1), ("B", "bond", 500, 1))
        code, report = detect_imbalance(
            portfolio, {"etf": 45, "bond": 55}, 5)
        self.assertEqual("OK", code)
        self.assertEqual(5.0, row_of(report, "etf")["difference"])
        self.assertEqual(-5.0, row_of(report, "bond")["difference"])
        self.assertEqual("ok", status_of(report, "etf"))
        self.assertEqual("ok", status_of(report, "bond"))
        self.assertFalse(report["imbalanced"])

    def test_a_gap_of_0_01_more_is_over_and_under(self):
        portfolio = make(("A", "etf", 5001, 1), ("B", "bond", 4999, 1))
        code, report = detect_imbalance(
            portfolio, {"etf": 45, "bond": 55}, 5)
        self.assertEqual(5.01, row_of(report, "etf")["difference"])
        self.assertEqual(-5.01, row_of(report, "bond")["difference"])
        self.assertEqual("over", status_of(report, "etf"))
        self.assertEqual("under", status_of(report, "bond"))
        self.assertEqual(["bond", "etf"], report["off_target"])

    def test_a_gap_of_0_01_less_is_ok(self):
        portfolio = make(("A", "etf", 4999, 1), ("B", "bond", 5001, 1))
        code, report = detect_imbalance(
            portfolio, {"etf": 45, "bond": 55}, 5)
        self.assertEqual("ok", status_of(report, "etf"))
        self.assertEqual("ok", status_of(report, "bond"))

    def test_a_gap_of_0_is_allowed_only_when_the_weights_match(self):
        portfolio = make(("A", "etf", 500, 1), ("B", "bond", 500, 1))
        on_target = detect_imbalance(portfolio, {"etf": 50, "bond": 50}, 0)
        self.assertFalse(on_target[1]["imbalanced"])
        near = detect_imbalance(portfolio, {"etf": 49.99, "bond": 50.01}, 0)
        self.assertTrue(near[1]["imbalanced"])

    def test_a_gap_of_50_is_the_most_that_can_be_allowed(self):
        portfolio = make(("A", "etf", 1000, 1))
        code, report = detect_imbalance(portfolio, {"bond": 100}, 50)
        self.assertEqual(-100.0, row_of(report, "bond")["difference"])
        self.assertEqual(100.0, row_of(report, "etf")["difference"])
        self.assertEqual(["bond", "etf"], report["off_target"])


class ValueBoundaries(unittest.TestCase):
    """The total value must be above 0."""

    def test_a_total_of_0_is_refused(self):
        portfolio = make(("A", "stock", 0, 5))
        self.assertEqual(("ZERO_VALUE", None),
                         detect_imbalance(portfolio, {"stock": 100}))

    def test_a_total_of_0_01_is_enough(self):
        portfolio = make(("A", "stock", 0.01, 1))
        code, report = detect_imbalance(portfolio, {"stock": 100})
        self.assertEqual("OK", code)
        self.assertEqual(0.01, report["value"])

    def test_a_type_worth_0_01_of_a_large_total_shows_0_weight(self):
        portfolio = make(("A", "stock", 100000, 1), ("B", "bond", 0.01, 1))
        code, report = detect_imbalance(
            portfolio, {"stock": 100}, 0)
        weights = {row["asset_type"]: row["weight"]
                   for row in report["rows"]}
        self.assertEqual({"stock": 100.0, "bond": 0.0}, weights)
        self.assertEqual("ok", status_of(report, "bond"))


if __name__ == "__main__":
    unittest.main()
