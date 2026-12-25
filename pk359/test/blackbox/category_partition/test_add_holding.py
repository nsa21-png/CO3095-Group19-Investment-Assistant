"""Black-box tests: category partition.

Tool: unittest. The specification is add_holding.txt, written in TSL (Test
Specification Language) with eight categories. The 36 test frames in
add_holding.tsl follow the TSL rules: each [error] choice gets one frame
of its own, and the other choices are combined, with [property] and [if]
selectors to keep, for example, fractions to non-bond assets. I made the
frames with a short script, not the TSLgenerator tool.

Representative values: symbol "VUSA", price 50.0, quantity 10 or 2.5, a
GBP portfolio, and US dollars at a rate of 0.8 for the foreign currency
(a cost of 40.0). A merged holding starts with 5 units at a cost of 30.0.
Expected values come from the weighted average cost formula
(5 * 30 + q * cost) / (5 + q).
Frames 1 to 12 are errors. Frames 13 to 36 each add or merge a holding.
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, add_holding)


def make_portfolio(account="GIA", setup="empty", asset_type="stock"):
    """Return a GBP portfolio set up for the frame."""
    portfolio = Portfolio("Main", account, "GBP")
    if setup == "fifty":
        for i in range(50):
            portfolio.holdings["S" + str(i)] = Holding(
                "S" + str(i), "stock", 1, 1.0)
    elif setup == "merge":
        portfolio.holdings["VUSA"] = Holding("VUSA", asset_type, 5, 30.0)
    return portfolio


# Frame, (account, setup, existing type), arguments after the portfolio
# (symbol, type, quantity, price, currency, rate), error code.
ERROR_FRAMES = [
    (2, ("GIA", "empty", None), (123, "stock", 10, 50.0, "GBP", None),
     "SYMBOL_NOT_TEXT"),
    (3, ("GIA", "empty", None), ("A B", "stock", 10, 50.0, "GBP", None),
     "SYMBOL_INVALID"),
    (4, ("GIA", "empty", None), ("VUSA", "gold", 10, 50.0, "GBP", None),
     "ASSET_TYPE_INVALID"),
    (5, ("ISA", "empty", None), ("VUSA", "crypto", 10, 50.0, "GBP", None),
     "CRYPTO_NOT_ALLOWED"),
    (6, ("GIA", "empty", None), ("VUSA", "stock", 0, 50.0, "GBP", None),
     "QUANTITY_INVALID"),
    (7, ("GIA", "empty", None), ("VUSA", "bond", 2.5, 50.0, "GBP", None),
     "BOND_WHOLE_UNITS"),
    (8, ("GIA", "empty", None), ("VUSA", "stock", 10, 0, "GBP", None),
     "PRICE_INVALID"),
    (9, ("GIA", "empty", None), ("VUSA", "stock", 10, 50.0, "JPY", 0.005),
     "CURRENCY_UNSUPPORTED"),
    (10, ("GIA", "empty", None), ("VUSA", "stock", 10, 50.0, "USD", None),
     "FX_RATE_MISSING"),
    (11, ("GIA", "fifty", None), ("VUSA", "stock", 10, 50.0, "GBP", None),
     "HOLDING_LIMIT"),
    (12, ("GIA", "merge", "stock"), ("VUSA", "bond", 10, 50.0, "GBP", None),
     "ASSET_TYPE_CONFLICT"),
]

# Frame, (type, account, quantity, currency, rate, new or merge),
# expected quantity and average cost.
VALID_FRAMES = [
    (13, ("stock", "GIA", 10, "GBP", None, "new"), 10, 50.0),
    (14, ("stock", "GIA", 10, "GBP", None, "merge"), 15, 43.333333),
    (15, ("stock", "GIA", 10, "USD", 0.8, "new"), 10, 40.0),
    (16, ("stock", "GIA", 10, "USD", 0.8, "merge"), 15, 36.666667),
    (17, ("stock", "GIA", 2.5, "GBP", None, "new"), 2.5, 50.0),
    (18, ("stock", "GIA", 2.5, "GBP", None, "merge"), 7.5, 36.666667),
    (19, ("stock", "GIA", 2.5, "USD", 0.8, "new"), 2.5, 40.0),
    (20, ("stock", "GIA", 2.5, "USD", 0.8, "merge"), 7.5, 33.333333),
    (21, ("stock", "ISA", 10, "GBP", None, "new"), 10, 50.0),
    (22, ("stock", "ISA", 10, "GBP", None, "merge"), 15, 43.333333),
    (23, ("stock", "ISA", 10, "USD", 0.8, "new"), 10, 40.0),
    (24, ("stock", "ISA", 10, "USD", 0.8, "merge"), 15, 36.666667),
    (25, ("stock", "ISA", 2.5, "GBP", None, "new"), 2.5, 50.0),
    (26, ("stock", "ISA", 2.5, "GBP", None, "merge"), 7.5, 36.666667),
    (27, ("stock", "ISA", 2.5, "USD", 0.8, "new"), 2.5, 40.0),
    (28, ("stock", "ISA", 2.5, "USD", 0.8, "merge"), 7.5, 33.333333),
    (29, ("bond", "GIA", 10, "GBP", None, "new"), 10, 50.0),
    (30, ("bond", "GIA", 10, "GBP", None, "merge"), 15, 43.333333),
    (31, ("bond", "GIA", 10, "USD", 0.8, "new"), 10, 40.0),
    (32, ("bond", "GIA", 10, "USD", 0.8, "merge"), 15, 36.666667),
    (33, ("crypto", "GIA", 10, "GBP", None, "new"), 10, 50.0),
    (34, ("crypto", "GIA", 10, "GBP", None, "merge"), 15, 43.333333),
    (35, ("crypto", "GIA", 10, "USD", 0.8, "new"), 10, 40.0),
    (36, ("crypto", "GIA", 10, "USD", 0.8, "merge"), 15, 36.666667),
]


class TestCategoryPartition(unittest.TestCase):
    """Tests built from the frames."""

    def test_frame_1_no_portfolio(self):
        """Frame 1. Expected: NO_PORTFOLIO."""
        self.assertEqual(
            ("NO_PORTFOLIO", None),
            add_holding(None, "VUSA", "stock", 10, 50.0))

    def test_error_frames(self):
        """Frames 2 to 12: the error code, and the portfolio is unchanged."""
        for frame, (account, setup, existing), arguments, code in (
                ERROR_FRAMES):
            with self.subTest(frame=frame):
                portfolio = make_portfolio(account, setup, existing)
                before = {
                    symbol: (h.asset_type, h.quantity, h.average_cost)
                    for symbol, h in portfolio.holdings.items()}
                symbol, asset_type, quantity, price, currency, rate = arguments
                result = add_holding(
                    portfolio, symbol, asset_type, quantity, price,
                    currency, rate)
                self.assertEqual((code, None), result)
                after = {
                    symbol: (h.asset_type, h.quantity, h.average_cost)
                    for symbol, h in portfolio.holdings.items()}
                self.assertEqual(before, after)

    def test_valid_frames(self):
        """Frames 13 to 36: OK, with the expected quantity and cost."""
        for frame, inputs, quantity, cost in VALID_FRAMES:
            with self.subTest(frame=frame):
                asset_type, account, amount, currency, rate, mode = inputs
                setup = "merge" if mode == "merge" else "empty"
                portfolio = make_portfolio(account, setup, asset_type)
                code, holding = add_holding(
                    portfolio, "VUSA", asset_type, amount, 50.0,
                    currency, rate)
                self.assertEqual("OK", code)
                self.assertAlmostEqual(quantity, holding.quantity)
                self.assertAlmostEqual(cost, holding.average_cost, places=4)
                self.assertIs(holding, portfolio.holdings["VUSA"])
                self.assertEqual(1, len(portfolio.holdings))


if __name__ == "__main__":
    unittest.main()
