"""White-box tests: loop testing (user story #17).

Tool: unittest. Each loop is run zero times (when that is possible), once,
twice, a typical number of times, the most that is allowed, and one more,
and the loop is left early by an error in the first, a middle and the last
round.

parse_targets_text
  L1  for each piece of the text: it runs at least once, because splitting
      a text always gives one piece. 1, 2, 6 pieces (one for each asset
      type) and 50 pieces (a repeated type ends it at the 7th piece).
check_targets
  L2  for each key of the dict: a dict with no key is refused before the
      loop, so it runs 1, 2 and 6 times, and the most a dict of asset
      types can hold is 6 (a seventh key must repeat a type).
detect_imbalance
  L3  for each row of the valuation (one for each holding): at least once,
      because a portfolio with no holdings is refused before the loop.
      1, 2, 50 (MAX_HOLDINGS) and 51 holdings are tried.
  L4  for each type that is held or has a target: 1, 2 and 6 types, and
      types that are only targets or only held.
"""

import unittest

from investment_assistant.portfolio import (
    ASSET_TYPES, MAX_HOLDINGS, Holding, Portfolio, check_targets,
    detect_imbalance, parse_targets_text)


def make(*rows):
    """Return a portfolio. A row is (symbol, type, quantity, price)."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol, asset_type, quantity, price in rows:
        portfolio.holdings[symbol] = Holding(
            symbol, asset_type, quantity, 1.0)
        if price is not None:
            portfolio.prices[symbol] = price
    return portfolio


def many(count, asset_type="stock"):
    """Return count holdings of 1 unit priced at 2."""
    return [(f"S{n}", asset_type, 1, 2.0) for n in range(count)]


class PieceLoop(unittest.TestCase):
    """L1: the pieces of the text."""

    def test_one_piece(self):
        self.assertEqual(("OK", {"cash": 100.0}),
                         parse_targets_text("cash=100"))

    def test_two_pieces(self):
        self.assertEqual(("OK", {"cash": 50.0, "etf": 50.0}),
                         parse_targets_text("cash=50,etf=50"))

    def test_one_piece_for_each_type(self):
        text = ",".join(f"{name}=10" for name in ASSET_TYPES)
        code, targets = parse_targets_text(text)
        self.assertEqual("OK", code)
        self.assertEqual(len(ASSET_TYPES), len(targets))

    def test_fifty_pieces_end_at_the_first_repeated_type(self):
        text = ",".join(f"{ASSET_TYPES[n % 6]}=1" for n in range(50))
        self.assertEqual(("TARGETS_DUPLICATE", None),
                         parse_targets_text(text))

    def test_a_bad_piece_in_the_first_round(self):
        self.assertEqual(("TARGETS_TEXT_INVALID", None),
                         parse_targets_text("x,cash=50,etf=50"))

    def test_a_bad_piece_in_a_middle_round(self):
        self.assertEqual(("TARGETS_TEXT_INVALID", None),
                         parse_targets_text("cash=50,x,etf=50"))

    def test_a_bad_piece_in_the_last_round(self):
        self.assertEqual(("TARGETS_TEXT_INVALID", None),
                         parse_targets_text("cash=50,etf=50,x"))

    def test_a_repeated_type_in_the_last_round(self):
        self.assertEqual(("TARGETS_DUPLICATE", None),
                         parse_targets_text("cash=50,etf=50,cash=0"))


class KeyLoop(unittest.TestCase):
    """L2: the keys of the dict."""

    def test_one_key(self):
        self.assertEqual("OK", check_targets({"bond": 100})[0])

    def test_two_keys(self):
        self.assertEqual("OK", check_targets({"bond": 50, "etf": 50})[0])

    def test_six_keys(self):
        targets = {name: 100 / 6 for name in ASSET_TYPES}
        code, clean = check_targets(targets)
        self.assertEqual("OK", code)
        self.assertEqual(6, len(clean))

    def test_a_seventh_key_repeats_a_type(self):
        targets = {name: 10 for name in ASSET_TYPES}
        targets["Bond"] = 40
        self.assertEqual("TARGETS_DUPLICATE", check_targets(targets)[0])

    def test_a_bad_key_in_the_first_round(self):
        self.assertEqual("TARGET_TYPE_INVALID", check_targets(
            {"x": 20, "bond": 40, "etf": 40})[0])

    def test_a_bad_value_in_a_middle_round(self):
        self.assertEqual("TARGET_VALUE_INVALID", check_targets(
            {"bond": 40, "etf": "40", "cash": 20})[0])

    def test_a_bad_key_in_the_last_round(self):
        self.assertEqual("TARGET_TYPE_INVALID", check_targets(
            {"bond": 40, "etf": 40, "x": 20})[0])


class HoldingLoop(unittest.TestCase):
    """L3: the holdings."""

    def test_one_holding(self):
        code, report = detect_imbalance(make(*many(1)), {"stock": 100})
        self.assertEqual(2.0, report["value"])

    def test_two_holdings(self):
        code, report = detect_imbalance(make(*many(2)), {"stock": 100})
        self.assertEqual(4.0, report["value"])

    def test_the_most_holdings_that_are_allowed(self):
        code, report = detect_imbalance(
            make(*many(MAX_HOLDINGS)), {"stock": 100})
        self.assertEqual(2.0 * MAX_HOLDINGS, report["value"])
        self.assertEqual(1, len(report["rows"]))

    def test_one_more_holding_than_is_allowed(self):
        code, report = detect_imbalance(
            make(*many(MAX_HOLDINGS + 1)), {"stock": 100})
        self.assertEqual("OK", code)
        self.assertEqual(2.0 * (MAX_HOLDINGS + 1), report["value"])

    def test_holdings_of_two_types_are_added_up_apart(self):
        rows = many(25) + [(f"B{n}", "bond", 1, 2.0) for n in range(25)]
        code, report = detect_imbalance(
            make(*rows), {"stock": 50, "bond": 50}, 0)
        self.assertFalse(report["imbalanced"])


class TypeLoop(unittest.TestCase):
    """L4: the types that are held or have a target."""

    def test_one_type(self):
        code, report = detect_imbalance(make(*many(3)), {"stock": 100})
        self.assertEqual(1, len(report["rows"]))

    def test_two_types(self):
        portfolio = make(("A", "stock", 1, 2.0), ("B", "bond", 1, 2.0))
        code, report = detect_imbalance(
            portfolio, {"stock": 50, "bond": 50})
        self.assertEqual(2, len(report["rows"]))

    def test_six_types(self):
        portfolio = make(*[(f"S{n}", name, 2 if name == "cash" else 1, 2.0)
                           for n, name in enumerate(ASSET_TYPES)])
        targets = {name: 100 / 6 for name in ASSET_TYPES}
        code, report = detect_imbalance(portfolio, targets, 0.01)
        self.assertEqual(6, len(report["rows"]))
        self.assertFalse(report["imbalanced"])

    def test_types_that_are_only_held_and_types_that_are_only_targets(self):
        portfolio = make(("A", "stock", 1, 2.0), ("B", "bond", 1, 2.0))
        code, report = detect_imbalance(
            portfolio, {"cash": 50, "etf": 50})
        self.assertEqual(
            ["bond", "cash", "etf", "stock"],
            sorted(row["asset_type"] for row in report["rows"]))


if __name__ == "__main__":
    unittest.main()
