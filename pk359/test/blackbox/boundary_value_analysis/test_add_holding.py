"""Black-box testing, technique: boundary value analysis.

Tool: unittest. Function under test: add_holding (user story #11).
Boundaries from the specification: symbol length 1 to 12, quantity above 0,
price above 0, bonds in whole units, at most 50 holdings in a portfolio,
and an exchange rate above 0 for a foreign-currency holding.
"""

import unittest

from investment_assistant.portfolio import Portfolio, add_holding, MAX_HOLDINGS


def portfolio_with(count):
    portfolio = Portfolio("Main", "GIA", "GBP")
    for index in range(count):
        add_holding(portfolio, "S" + str(index), "stock", 1, 1.0)
    return portfolio


def add(
    portfolio=None,
    symbol="VUSA",
    asset_type="stock",
    quantity=10,
    unit_price=50.0,
    currency="GBP",
    fx_rate=None,
):
    if portfolio is None:
        portfolio = Portfolio("Main", "GIA", "GBP")
    return add_holding(
        portfolio, symbol, asset_type, quantity, unit_price, currency, fx_rate
    )


class SymbolLengthBoundaries(unittest.TestCase):
    def test_empty_symbol_is_rejected(self):
        self.assertEqual(add(symbol="")[0], "SYMBOL_INVALID")

    def test_one_character_symbol_is_accepted(self):
        self.assertEqual(add(symbol="A")[0], "OK")

    def test_twelve_character_symbol_is_accepted(self):
        self.assertEqual(add(symbol="A" * 12)[0], "OK")

    def test_thirteen_character_symbol_is_rejected(self):
        self.assertEqual(add(symbol="A" * 13)[0], "SYMBOL_INVALID")


class QuantityBoundaries(unittest.TestCase):
    def test_negative_quantity_is_rejected(self):
        self.assertEqual(add(quantity=-1)[0], "QUANTITY_INVALID")

    def test_zero_quantity_is_rejected(self):
        self.assertEqual(add(quantity=0)[0], "QUANTITY_INVALID")

    def test_smallest_fraction_of_a_stock_is_accepted(self):
        self.assertEqual(add(quantity=0.0001)[0], "OK")

    def test_one_bond_is_accepted(self):
        self.assertEqual(add(asset_type="bond", quantity=1)[0], "OK")

    def test_part_of_a_bond_is_rejected(self):
        self.assertEqual(
            add(asset_type="bond", quantity=1.5)[0], "BOND_WHOLE_UNITS"
        )

    def test_just_under_one_bond_is_rejected(self):
        self.assertEqual(
            add(asset_type="bond", quantity=0.99)[0], "BOND_WHOLE_UNITS"
        )


class PriceBoundaries(unittest.TestCase):
    def test_negative_price_is_rejected(self):
        self.assertEqual(add(unit_price=-0.01)[0], "PRICE_INVALID")

    def test_zero_price_is_rejected(self):
        self.assertEqual(add(unit_price=0)[0], "PRICE_INVALID")

    def test_smallest_price_is_accepted(self):
        self.assertEqual(add(unit_price=0.01)[0], "OK")


class ForeignCurrencyBoundaries(unittest.TestCase):
    def test_zero_rate_is_rejected(self):
        self.assertEqual(add(currency="USD", fx_rate=0)[0], "FX_RATE_MISSING")

    def test_smallest_rate_is_accepted(self):
        self.assertEqual(add(currency="USD", fx_rate=0.0001)[0], "OK")

    def test_cost_is_converted_with_the_rate(self):
        code, holding = add(currency="USD", unit_price=100, fx_rate=0.8)
        self.assertEqual(code, "OK")
        self.assertAlmostEqual(holding.average_cost, 80.0)


class HoldingCountBoundaries(unittest.TestCase):
    def test_forty_ninth_holding_still_allows_a_fiftieth(self):
        self.assertEqual(
            add(portfolio_with(MAX_HOLDINGS - 1), symbol="NEW")[0], "OK"
        )

    def test_fiftieth_holding_blocks_a_new_symbol(self):
        self.assertEqual(
            add(portfolio_with(MAX_HOLDINGS), symbol="NEW")[0], "HOLDING_LIMIT"
        )

    def test_full_portfolio_still_accepts_more_of_an_existing_symbol(self):
        self.assertEqual(
            add(portfolio_with(MAX_HOLDINGS), symbol="S0")[0], "OK"
        )


if __name__ == "__main__":
    unittest.main()
