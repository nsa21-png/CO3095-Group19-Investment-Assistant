"""Black-box tests: equivalence partitioning (user story #17).

Tool: unittest. Each input of parse_targets_text, check_targets and
detect_imbalance is split into classes that the specification treats the
same way, and one or more values of each class are tried.

parse_targets_text(text)
  text           not text | blank | one piece | several pieces
  separator      = | :
  percent sign   none | after the number
  case           lower | upper | mixed
  bad piece      no type | no number | no separator | two numbers
  repeat         the same type twice (also in another case)
check_targets(targets)
  targets        not a dict | empty | a dict
  key            asset type | asset type in another case or with spaces |
                 not an asset type | not text
  value          0 to 100 | below 0 | above 100 | text | True | None
  total          100 | within 0.05 of 100 | further away
detect_imbalance(portfolio, targets, gap)
  portfolio      missing | no holdings | worth 0 | in one type | in several
  targets        not valid (one class for each code) | valid
  gap            not a number | below 0 | above 50 | from 0 to 50
  weights        all on target | one over | one under | over and under
  type not held  a target for a type that is not held (weight 0)
  type untargeted a held type with no target (target 0)
  prices         all priced | some not priced | cash
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, check_targets, detect_imbalance,
    parse_targets_text)


def make(*rows, account="GIA"):
    """Return a portfolio. A row is (symbol, type, quantity, price)."""
    portfolio = Portfolio("Main", account, "GBP")
    for symbol, asset_type, quantity, price in rows:
        portfolio.holdings[symbol] = Holding(
            symbol, asset_type, quantity, 1.0)
        if price is not None:
            portfolio.prices[symbol] = price
    return portfolio


def rows_of(report):
    """Return {type: (weight, target, difference, status)}."""
    return {row["asset_type"]: (row["weight"], row["target"],
                                row["difference"], row["status"])
            for row in report["rows"]}


class ParseTargetsTextClasses(unittest.TestCase):
    """Classes of text."""

    def test_text_that_is_not_text(self):
        for value in (None, 5, 60.5, ["stock=100"], {"stock": 100}, b"x"):
            with self.subTest(value=value):
                self.assertEqual(("TARGETS_TEXT_INVALID", None),
                                 parse_targets_text(value))

    def test_blank_text(self):
        for value in ("", " ", "\t", " \n "):
            with self.subTest(value=value):
                self.assertEqual(("TARGETS_TEXT_INVALID", None),
                                 parse_targets_text(value))

    def test_one_piece_and_several_pieces(self):
        self.assertEqual(("OK", {"etf": 100.0}),
                         parse_targets_text("etf=100"))
        self.assertEqual(
            ("OK", {"stock": 60.0, "bond": 30.0, "cash": 10.0}),
            parse_targets_text("stock=60, bond=30, cash=10"))

    def test_the_two_separators(self):
        self.assertEqual(("OK", {"stock": 60.0, "cash": 40.0}),
                         parse_targets_text("stock:60, cash:40"))

    def test_a_percent_sign_and_spaces_are_allowed(self):
        self.assertEqual(
            ("OK", {"stock": 60.0, "cash": 40.0}),
            parse_targets_text("  stock = 60 % ,cash :40%  "))

    def test_the_case_of_the_type_is_not_important(self):
        for text in ("STOCK=100", "Stock=100", "sToCk=100"):
            with self.subTest(text=text):
                self.assertEqual(("OK", {"stock": 100.0}),
                                 parse_targets_text(text))

    def test_decimals(self):
        self.assertEqual(("OK", {"stock": 33.5, "bond": 66.5}),
                         parse_targets_text("stock=33.5,bond=66.5"))

    def test_pieces_that_do_not_fit(self):
        for text in ("stock", "=60", "stock=", "stock 60", "stock==60",
                     "stock=6 0", "stock=60=70", "st ock=60", "60=stock",
                     "stock=-5", "stock=+5", "stock=1e2", "stock=abc",
                     "stock=60,bond", "stock=60,,bond=40", "s1=10"):
            with self.subTest(text=text):
                self.assertEqual(("TARGETS_TEXT_INVALID", None),
                                 parse_targets_text(text))

    def test_a_type_that_is_not_an_asset_type_is_read_but_not_checked(self):
        self.assertEqual(("OK", {"gold": 100.0}),
                         parse_targets_text("gold=100"))

    def test_the_same_type_twice(self):
        for text in ("stock=50,stock=50", "stock=50, STOCK=50",
                     "stock=10,bond=40,Stock=50"):
            with self.subTest(text=text):
                self.assertEqual(("TARGETS_DUPLICATE", None),
                                 parse_targets_text(text))


class CheckTargetsClasses(unittest.TestCase):
    """Classes of targets."""

    def test_targets_that_are_not_a_dict_or_are_empty(self):
        for value in (None, "stock=100", [("stock", 100)], 100, {}):
            with self.subTest(value=value):
                self.assertEqual(("TARGETS_INVALID", None),
                                 check_targets(value))

    def test_a_valid_dict(self):
        self.assertEqual(
            ("OK", {"stock": 60.0, "bond": 30.0, "cash": 10.0}),
            check_targets({"stock": 60, "bond": 30, "cash": 10}))

    def test_every_asset_type_is_accepted(self):
        for name in ("stock", "etf", "fund", "bond", "cash", "crypto"):
            with self.subTest(name=name):
                self.assertEqual(("OK", {name: 100.0}),
                                 check_targets({name: 100}))

    def test_keys_in_another_case_or_with_spaces(self):
        self.assertEqual(
            ("OK", {"stock": 60.0, "bond": 40.0}),
            check_targets({" STOCK ": 60, "Bond": 40}))

    def test_keys_that_are_not_asset_types(self):
        for key in ("gold", "", " ", "stocks", "property"):
            with self.subTest(key=key):
                self.assertEqual(
                    ("TARGET_TYPE_INVALID", None),
                    check_targets({"stock": 50, key: 50}))

    def test_keys_that_are_not_text(self):
        for key in (5, None, 1.5, ("stock",), True):
            with self.subTest(key=key):
                self.assertEqual(
                    ("TARGET_TYPE_INVALID", None),
                    check_targets({"stock": 50, key: 50}))

    def test_two_keys_for_one_type(self):
        self.assertEqual(("TARGETS_DUPLICATE", None),
                         check_targets({"stock": 50, "STOCK": 50}))
        self.assertEqual(("TARGETS_DUPLICATE", None),
                         check_targets({"stock": 50, " Stock ": 50}))

    def test_values_that_are_not_in_range_or_not_numbers(self):
        for value in (-1, 101, -0.5, 1000, "50", None, True, False, [50],
                      float("nan"), float("inf")):
            with self.subTest(value=value):
                self.assertEqual(
                    ("TARGET_VALUE_INVALID", None),
                    check_targets({"stock": value, "cash": 50}))

    def test_whole_numbers_and_decimals_are_both_fine(self):
        self.assertEqual(("OK", {"stock": 50.0, "cash": 50.0}),
                         check_targets({"stock": 50, "cash": 50.0}))

    def test_a_total_that_is_not_100(self):
        for targets in ({"stock": 50, "cash": 40}, {"stock": 60, "cash": 60},
                        {"stock": 0}, {"stock": 99.9}, {"stock": 0.1}):
            with self.subTest(targets=targets):
                self.assertEqual(("TARGETS_SUM_INVALID", None),
                                 check_targets(targets))

    def test_a_total_within_0_05_of_100(self):
        self.assertEqual("OK", check_targets(
            {"stock": 33.33, "bond": 33.33, "cash": 33.34})[0])
        self.assertEqual("OK", check_targets(
            {"stock": 33.33, "bond": 33.33, "cash": 33.33})[0])

    def test_the_dict_given_is_not_changed(self):
        targets = {" STOCK ": 60, "Bond": 40}
        check_targets(targets)
        self.assertEqual({" STOCK ": 60, "Bond": 40}, targets)


class DetectImbalanceInputClasses(unittest.TestCase):
    """Classes of portfolio, targets and gap."""

    def test_a_missing_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", None),
                         detect_imbalance(None, {"stock": 100}))

    def test_a_portfolio_with_no_holdings(self):
        self.assertEqual(("EMPTY_PORTFOLIO", None),
                         detect_imbalance(make(), {"stock": 100}))

    def test_a_portfolio_worth_nothing(self):
        portfolio = make(("A", "stock", 0, 10))
        self.assertEqual(("ZERO_VALUE", None),
                         detect_imbalance(portfolio, {"stock": 100}))

    def test_each_kind_of_bad_targets_gives_its_own_code(self):
        portfolio = make(("A", "stock", 1, 10))
        for targets, code in [
                ("stock=100", "TARGETS_INVALID"), ({}, "TARGETS_INVALID"),
                ({"gold": 100}, "TARGET_TYPE_INVALID"),
                ({"stock": "100"}, "TARGET_VALUE_INVALID"),
                ({"stock": 50}, "TARGETS_SUM_INVALID"),
                ({"stock": 50, "STOCK": 50}, "TARGETS_DUPLICATE")]:
            with self.subTest(targets=targets):
                self.assertEqual((code, None),
                                 detect_imbalance(portfolio, targets))

    def test_each_kind_of_bad_gap(self):
        portfolio = make(("A", "stock", 1, 10))
        for gap in ("5", None, True, -1, 51, float("nan"), [5]):
            with self.subTest(gap=gap):
                self.assertEqual(
                    ("TOLERANCE_INVALID", None),
                    detect_imbalance(portfolio, {"stock": 100}, gap))

    def test_the_order_of_the_checks(self):
        self.assertEqual("NO_PORTFOLIO", detect_imbalance(
            None, "bad", "bad")[0])
        self.assertEqual("TARGETS_INVALID", detect_imbalance(
            make(), "bad", "bad")[0])
        self.assertEqual("TOLERANCE_INVALID", detect_imbalance(
            make(), {"stock": 100}, "bad")[0])
        self.assertEqual("EMPTY_PORTFOLIO", detect_imbalance(
            make(), {"stock": 100}, 5)[0])

    def test_targets_in_another_case_are_accepted(self):
        portfolio = make(("A", "stock", 1, 10))
        code, report = detect_imbalance(portfolio, {" STOCK ": 100})
        self.assertEqual("OK", code)
        self.assertEqual("stock", report["rows"][0]["asset_type"])


class DetectImbalanceReportClasses(unittest.TestCase):
    """Classes of balance."""

    def setUp(self):
        # 500 etf, 300 bond, 200 cash: weights 50, 30 and 20.
        self.portfolio = make(("VUSA", "etf", 50, 10.0),
                              ("GILT", "bond", 30, 10.0),
                              ("CASH", "cash", 200, None))

    def test_all_types_on_target(self):
        code, report = detect_imbalance(
            self.portfolio, {"etf": 50, "bond": 30, "cash": 20})
        self.assertEqual("OK", code)
        self.assertFalse(report["imbalanced"])
        self.assertEqual([], report["off_target"])
        self.assertEqual({"etf": (50.0, 50.0, 0.0, "ok"),
                          "bond": (30.0, 30.0, 0.0, "ok"),
                          "cash": (20.0, 20.0, 0.0, "ok")},
                         rows_of(report))

    def test_one_type_over_and_the_rest_ok(self):
        code, report = detect_imbalance(
            self.portfolio, {"etf": 40, "bond": 35, "cash": 25})
        self.assertEqual({"etf": (50.0, 40.0, 10.0, "over"),
                          "bond": (30.0, 35.0, -5.0, "ok"),
                          "cash": (20.0, 25.0, -5.0, "ok")},
                         rows_of(report))
        self.assertEqual(["etf"], report["off_target"])
        self.assertTrue(report["imbalanced"])

    def test_one_type_under_and_the_rest_ok(self):
        code, report = detect_imbalance(
            self.portfolio, {"etf": 47, "bond": 36, "cash": 17})
        self.assertEqual({"etf": (50.0, 47.0, 3.0, "ok"),
                          "bond": (30.0, 36.0, -6.0, "under"),
                          "cash": (20.0, 17.0, 3.0, "ok")},
                         rows_of(report))
        self.assertEqual(["bond"], report["off_target"])

    def test_over_and_under_together(self):
        code, report = detect_imbalance(
            self.portfolio, {"etf": 30, "bond": 50, "cash": 20})
        self.assertEqual("over", rows_of(report)["etf"][3])
        self.assertEqual("under", rows_of(report)["bond"][3])
        self.assertEqual(["bond", "etf"], report["off_target"])

    def test_a_target_for_a_type_that_is_not_held(self):
        code, report = detect_imbalance(
            self.portfolio, {"etf": 40, "bond": 30, "cash": 20, "stock": 10})
        self.assertEqual((0.0, 10.0, -10.0, "under"),
                         rows_of(report)["stock"])
        self.assertTrue(report["rows"][0]["targeted"])

    def test_a_held_type_with_no_target(self):
        code, report = detect_imbalance(
            self.portfolio, {"etf": 60, "bond": 40})
        self.assertEqual((20.0, 0.0, 20.0, "over"), rows_of(report)["cash"])
        cash = [row for row in report["rows"]
                if row["asset_type"] == "cash"][0]
        self.assertFalse(cash["targeted"])

    def test_a_larger_gap_allows_more(self):
        targets = {"etf": 30, "bond": 50, "cash": 20}
        self.assertTrue(detect_imbalance(
            self.portfolio, targets, 19.99)[1]["imbalanced"])
        self.assertFalse(detect_imbalance(
            self.portfolio, targets, 20)[1]["imbalanced"])

    def test_several_holdings_of_one_type_are_added_up(self):
        portfolio = make(("A", "stock", 10, 10.0), ("B", "stock", 10, 30.0),
                         ("C", "cash", 100, None))
        code, report = detect_imbalance(
            portfolio, {"stock": 80, "cash": 20})
        self.assertEqual({"stock": (80.0, 80.0, 0.0, "ok"),
                          "cash": (20.0, 20.0, 0.0, "ok")},
                         rows_of(report))
        self.assertEqual(500.0, report["value"])

    def test_prices_all_priced_some_unpriced_and_cash(self):
        portfolio = make(("A", "stock", 10, 20.0), ("B", "bond", 100, None),
                         ("CASH", "cash", 100, 99.0))
        code, report = detect_imbalance(
            portfolio, {"stock": 50, "bond": 25, "cash": 25})
        self.assertEqual(400.0, report["value"])
        self.assertEqual(["B"], report["unpriced"])
        self.assertEqual((25.0, 25.0, 0.0, "ok"),
                         rows_of(report)["cash"])

    def test_the_account_type_does_not_change_the_result(self):
        targets = {"etf": 50, "bond": 30, "cash": 20}
        plain = detect_imbalance(self.portfolio, targets)
        self.portfolio.account_type = "ISA"
        self.assertEqual(plain, detect_imbalance(self.portfolio, targets))

    def test_the_currency_is_the_portfolio_currency(self):
        self.portfolio.base_currency = "USD"
        code, report = detect_imbalance(self.portfolio, {"etf": 100})
        self.assertEqual("USD", report["currency"])

    def test_the_portfolio_is_not_changed(self):
        before = (dict(self.portfolio.holdings), dict(self.portfolio.prices))
        detect_imbalance(self.portfolio, {"etf": 100})
        self.assertEqual(before, (self.portfolio.holdings,
                                  self.portfolio.prices))


if __name__ == "__main__":
    unittest.main()
