"""Black-box tests: category partition (user story #15).

Tool: unittest. The specifications are portfolio_performance.txt and
value_holding.txt, written in TSL (Test Specification Language). The test
frames in the .tsl files follow the TSL rules: each [error] choice gets one
frame of its own, and the other choices are combined, with [property] and
[if] selectors (for example, "set for some" prices only go with several
holdings, and a market choice only goes with prices that are set). The
frames were made with a short script. Replace the .tsl files with the
output of the TSLgenerator tool if the course tool is available; the
specifications are written to be valid input for it.

Each test runs every frame of its function as a sub-test. The expected
results come from a small oracle in this file, written from the
specification and not from the code:
  portfolio_performance  24 frames: 2 errors and 22 valid
  value_holding          28 frames: all valid
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, portfolio_performance, value_holding)


# PORTFOLIO_PERFORMANCE-BEGIN
PORTFOLIO_PERFORMANCE_FRAMES = [
    (1, True, {"Portfolio": "missing"}),
    (2, True, {"Holdings": "none"}),
    (3, False,
     {"Portfolio": "present", "Holdings": "one holding",
      "Prices": "set for all", "Market": "above cost", "Cash": "none held"}),
    (4, False,
     {"Portfolio": "present", "Holdings": "one holding",
      "Prices": "set for all", "Market": "above cost", "Cash": "held"}),
    (5, False,
     {"Portfolio": "present", "Holdings": "one holding",
      "Prices": "set for all", "Market": "below cost", "Cash": "none held"}),
    (6, False,
     {"Portfolio": "present", "Holdings": "one holding",
      "Prices": "set for all", "Market": "below cost", "Cash": "held"}),
    (7, False,
     {"Portfolio": "present", "Holdings": "one holding",
      "Prices": "set for all", "Market": "equal to cost",
      "Cash": "none held"}),
    (8, False,
     {"Portfolio": "present", "Holdings": "one holding",
      "Prices": "set for all", "Market": "equal to cost", "Cash": "held"}),
    (9, False,
     {"Portfolio": "present", "Holdings": "one holding", "Prices": "not set",
      "Cash": "none held"}),
    (10, False,
     {"Portfolio": "present", "Holdings": "one holding", "Prices": "not set",
      "Cash": "held"}),
    (11, False,
     {"Portfolio": "present", "Holdings": "several holdings",
      "Prices": "set for all", "Market": "above cost", "Cash": "none held"}),
    (12, False,
     {"Portfolio": "present", "Holdings": "several holdings",
      "Prices": "set for all", "Market": "above cost", "Cash": "held"}),
    (13, False,
     {"Portfolio": "present", "Holdings": "several holdings",
      "Prices": "set for all", "Market": "below cost", "Cash": "none held"}),
    (14, False,
     {"Portfolio": "present", "Holdings": "several holdings",
      "Prices": "set for all", "Market": "below cost", "Cash": "held"}),
    (15, False,
     {"Portfolio": "present", "Holdings": "several holdings",
      "Prices": "set for all", "Market": "equal to cost",
      "Cash": "none held"}),
    (16, False,
     {"Portfolio": "present", "Holdings": "several holdings",
      "Prices": "set for all", "Market": "equal to cost", "Cash": "held"}),
    (17, False,
     {"Portfolio": "present", "Holdings": "several holdings",
      "Prices": "set for some", "Market": "above cost", "Cash": "none held"}),
    (18, False,
     {"Portfolio": "present", "Holdings": "several holdings",
      "Prices": "set for some", "Market": "above cost", "Cash": "held"}),
    (19, False,
     {"Portfolio": "present", "Holdings": "several holdings",
      "Prices": "set for some", "Market": "below cost", "Cash": "none held"}),
    (20, False,
     {"Portfolio": "present", "Holdings": "several holdings",
      "Prices": "set for some", "Market": "below cost", "Cash": "held"}),
    (21, False,
     {"Portfolio": "present", "Holdings": "several holdings",
      "Prices": "set for some", "Market": "equal to cost",
      "Cash": "none held"}),
    (22, False,
     {"Portfolio": "present", "Holdings": "several holdings",
      "Prices": "set for some", "Market": "equal to cost", "Cash": "held"}),
    (23, False,
     {"Portfolio": "present", "Holdings": "several holdings",
      "Prices": "not set", "Cash": "none held"}),
    (24, False,
     {"Portfolio": "present", "Holdings": "several holdings",
      "Prices": "not set", "Cash": "held"}),
]
# PORTFOLIO_PERFORMANCE-END
# VALUE_HOLDING-BEGIN
VALUE_HOLDING_FRAMES = [
    (1, False, {"Asset": "cash", "Cost": "above 0", "Price": "not given"}),
    (2, False, {"Asset": "cash", "Cost": "above 0", "Price": "not a number"}),
    (3, False, {"Asset": "cash", "Cost": "above 0", "Price": "zero or less"}),
    (4, False,
     {"Asset": "cash", "Cost": "above 0", "Price": "too big to value"}),
    (5, False,
     {"Asset": "cash", "Cost": "above 0", "Price": "above the average cost"}),
    (6, False,
     {"Asset": "cash", "Cost": "above 0", "Price": "below the average cost"}),
    (7, False,
     {"Asset": "cash", "Cost": "above 0",
      "Price": "equal to the average cost"}),
    (8, False, {"Asset": "cash", "Cost": "0", "Price": "not given"}),
    (9, False, {"Asset": "cash", "Cost": "0", "Price": "not a number"}),
    (10, False, {"Asset": "cash", "Cost": "0", "Price": "zero or less"}),
    (11, False, {"Asset": "cash", "Cost": "0", "Price": "too big to value"}),
    (12, False,
     {"Asset": "cash", "Cost": "0", "Price": "above the average cost"}),
    (13, False,
     {"Asset": "cash", "Cost": "0", "Price": "below the average cost"}),
    (14, False,
     {"Asset": "cash", "Cost": "0", "Price": "equal to the average cost"}),
    (15, False,
     {"Asset": "not cash", "Cost": "above 0", "Price": "not given"}),
    (16, False,
     {"Asset": "not cash", "Cost": "above 0", "Price": "not a number"}),
    (17, False,
     {"Asset": "not cash", "Cost": "above 0", "Price": "zero or less"}),
    (18, False,
     {"Asset": "not cash", "Cost": "above 0", "Price": "too big to value"}),
    (19, False,
     {"Asset": "not cash", "Cost": "above 0",
      "Price": "above the average cost"}),
    (20, False,
     {"Asset": "not cash", "Cost": "above 0",
      "Price": "below the average cost"}),
    (21, False,
     {"Asset": "not cash", "Cost": "above 0",
      "Price": "equal to the average cost"}),
    (22, False, {"Asset": "not cash", "Cost": "0", "Price": "not given"}),
    (23, False, {"Asset": "not cash", "Cost": "0", "Price": "not a number"}),
    (24, False, {"Asset": "not cash", "Cost": "0", "Price": "zero or less"}),
    (25, False,
     {"Asset": "not cash", "Cost": "0", "Price": "too big to value"}),
    (26, False,
     {"Asset": "not cash", "Cost": "0", "Price": "above the average cost"}),
    (27, False,
     {"Asset": "not cash", "Cost": "0", "Price": "below the average cost"}),
    (28, False,
     {"Asset": "not cash", "Cost": "0", "Price": "equal to the average cost"}),
]
# VALUE_HOLDING-END


def build(choices):
    """Return a portfolio for a valid frame of portfolio_performance."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    holdings = [("VUSA", "etf", 10, 10.0)]
    if choices["Holdings"] == "several holdings":
        holdings += [("AAPL", "stock", 2, 150.0), ("GILT", "bond", 5, 100.0)]
    for symbol, kind, quantity, cost in holdings:
        portfolio.holdings[symbol] = Holding(symbol, kind, quantity, cost)
    if choices["Cash"] == "held":
        portfolio.holdings["CASH"] = Holding("CASH", "cash", 50, 1.0)
    share = {"above cost": 1.2, "below cost": 0.8,
             "equal to cost": 1.0}.get(choices.get("Market"))
    priced = ["VUSA", "AAPL", "GILT"] if (
        choices["Prices"] == "set for all") else (
        ["VUSA"] if choices["Prices"] == "set for some" else [])
    for symbol in priced:
        if symbol in portfolio.holdings:
            portfolio.prices[symbol] = (
                portfolio.holdings[symbol].average_cost * share)
    return portfolio


def oracle(portfolio):
    """Work out the report from the rules of the specification."""
    rows = []
    for holding in portfolio.holdings.values():
        cost = holding.quantity * holding.average_cost
        price = portfolio.prices.get(holding.symbol)
        if holding.asset_type == "cash":
            value, priced = holding.quantity, True
        elif price is None:
            value, priced = cost, False
        else:
            value, priced = holding.quantity * price, True
        rows.append((holding.symbol, holding.asset_type, cost, value,
                     priced))
    rows.sort(key=lambda row: (-round(row[3], 2), row[0]))
    cost = sum(round(row[2], 2) for row in rows)
    value = sum(round(row[3], 2) for row in rows)
    eligible = [(round((row[3] / row[2] - 1) * 100, 2), row[0])
                for row in rows if row[4] and row[1] != "cash"]
    top = max([e[0] for e in eligible], default=None)
    bottom = min([e[0] for e in eligible], default=None)
    return {
        "order": [row[0] for row in rows],
        "cost": cost, "value": value, "gain": value - cost,
        "weights": [row[3] / value * 100 for row in rows],
        "unpriced": sorted(row[0] for row in rows if not row[4]),
        # A tie goes to the holding with the larger value (first in rows).
        "best": next((e[1] for e in eligible if e[0] == top), None),
        "worst": next((e[1] for e in eligible if e[0] == bottom), None),
    }


def usable(price, quantity):
    """True when a price can be used to value `quantity` units."""
    return (isinstance(price, (int, float)) and not isinstance(price, bool)
            and 0 < price < float("inf") and quantity * price < float("inf"))


class TestCategoryPartition(unittest.TestCase):
    """Tests built from the frames."""

    def test_portfolio_performance_frames(self):
        for number, error, choices in PORTFOLIO_PERFORMANCE_FRAMES:
            with self.subTest(frame=number):
                if error:
                    if "Portfolio" in choices:
                        self.assertEqual(
                            ("NO_PORTFOLIO", None),
                            portfolio_performance(None))
                    else:
                        self.assertEqual(
                            ("EMPTY_PORTFOLIO", None),
                            portfolio_performance(
                                Portfolio("Main", "GIA", "GBP")))
                    continue
                portfolio = build(choices)
                expected = oracle(portfolio)
                code, report = portfolio_performance(portfolio)
                self.assertEqual("OK", code)
                self.assertEqual("GBP", report["currency"])
                self.assertEqual(
                    expected["order"], [r["symbol"] for r in report["rows"]])
                for key in ("cost", "value", "gain"):
                    self.assertAlmostEqual(
                        expected[key], report[key], delta=0.011)
                for weight, row in zip(expected["weights"], report["rows"]):
                    self.assertAlmostEqual(weight, row["weight"], delta=0.011)
                self.assertEqual(expected["unpriced"], report["unpriced"])
                self.assertEqual(expected["best"], report["best"])
                self.assertEqual(expected["worst"], report["worst"])

    def test_value_holding_frames(self):
        for number, error, choices in VALUE_HOLDING_FRAMES:
            with self.subTest(frame=number):
                kind = "cash" if choices["Asset"] == "cash" else "stock"
                average = 0.0 if choices["Cost"] == "0" else 10.0
                holding = Holding("X", kind, 4, average)
                base = average if average else 10.0
                price = {
                    "not given": None, "not a number": "5", "zero or less": 0,
                    "too big to value": 1e308,
                    "above the average cost": base * 1.5,
                    "below the average cost": base * 0.5,
                    "equal to the average cost": average,
                }[choices["Price"]]
                row = value_holding(holding, price)
                cost = 4 * average
                if kind == "cash":
                    value, priced = 4.0, True
                elif usable(price, 4):
                    value, priced = 4 * price, True
                else:
                    value, priced = cost, False
                self.assertEqual(priced, row["priced"])
                self.assertAlmostEqual(cost, row["cost"], delta=0.005)
                self.assertAlmostEqual(value, row["value"], delta=0.005)
                self.assertAlmostEqual(value - cost, row["gain"], delta=0.011)
                if cost > 0:
                    self.assertAlmostEqual(
                        (value - cost) / cost * 100, row["gain_percent"],
                        delta=0.006)
                else:
                    self.assertIsNone(row["gain_percent"])


if __name__ == "__main__":
    unittest.main()
