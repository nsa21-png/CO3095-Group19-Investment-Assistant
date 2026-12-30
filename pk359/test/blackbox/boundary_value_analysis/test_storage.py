"""Black-box testing, technique: boundary value analysis.

Tool: unittest. Functions under test: save_portfolios, load_portfolios and
parse_portfolio_json (user story #12). Boundaries from the specification:
file size up to 1,000,000 bytes, schema version 1, at most 10 portfolios
in a file, and 50 holdings in a portfolio.
"""

import json
import os
import tempfile
import unittest

from investment_assistant.portfolio import (
    Portfolio,
    add_holding,
    create_portfolio,
    MAX_FILE_BYTES,
    load_portfolios,
    parse_portfolio_json,
    save_portfolios,
)


def stored_portfolio(name="P0"):
    return {
        "name": name,
        "account_type": "GIA",
        "base_currency": "GBP",
        "holdings": [],
    }


def file_text(version=1, portfolios=None):
    if portfolios is None:
        portfolios = [stored_portfolio()]
    return json.dumps({"version": version, "portfolios": portfolios})


class SchemaVersionBoundaries(unittest.TestCase):
    def test_version_zero_is_rejected(self):
        self.assertEqual(
            parse_portfolio_json(file_text(version=0))[0], "BAD_VERSION"
        )

    def test_version_one_is_accepted(self):
        self.assertEqual(parse_portfolio_json(file_text(version=1))[0], "OK")

    def test_version_two_is_rejected_as_newer(self):
        self.assertEqual(
            parse_portfolio_json(file_text(version=2))[0], "NEWER_VERSION"
        )


class PortfolioCountBoundaries(unittest.TestCase):
    @staticmethod
    def many(count):
        return [stored_portfolio("P" + str(i)) for i in range(count)]

    def test_no_portfolios_is_accepted(self):
        self.assertEqual(
            parse_portfolio_json(file_text(portfolios=[])), ("OK", {})
        )

    def test_ten_portfolios_are_accepted(self):
        self.assertEqual(
            parse_portfolio_json(file_text(portfolios=self.many(10)))[0], "OK"
        )

    def test_eleven_portfolios_are_rejected(self):
        code = parse_portfolio_json(file_text(portfolios=self.many(11)))[0]
        self.assertEqual(code, "TOO_MANY_PORTFOLIOS")


class HoldingBoundaries(unittest.TestCase):
    @staticmethod
    def with_holding(quantity, cost):
        entry = stored_portfolio()
        entry["holdings"] = [
            {
                "symbol": "VUSA",
                "asset_type": "etf",
                "quantity": quantity,
                "average_cost": cost,
            }
        ]
        return file_text(portfolios=[entry])

    def test_zero_quantity_is_rejected(self):
        self.assertEqual(
            parse_portfolio_json(self.with_holding(0, 5))[0],
            "QUANTITY_INVALID:0",
        )

    def test_smallest_quantity_is_accepted(self):
        self.assertEqual(
            parse_portfolio_json(self.with_holding(0.0001, 5))[0], "OK"
        )

    def test_zero_cost_is_rejected(self):
        self.assertEqual(
            parse_portfolio_json(self.with_holding(1, 0))[0], "COST_INVALID:0"
        )

    def test_fifty_holdings_are_accepted(self):
        entry = stored_portfolio()
        entry["holdings"] = [
            {
                "symbol": "S" + str(i),
                "asset_type": "stock",
                "quantity": 1,
                "average_cost": 1,
            }
            for i in range(50)
        ]
        self.assertEqual(
            parse_portfolio_json(file_text(portfolios=[entry]))[0], "OK"
        )

    def test_fifty_one_holdings_are_rejected(self):
        entry = stored_portfolio()
        entry["holdings"] = [
            {
                "symbol": "S" + str(i),
                "asset_type": "stock",
                "quantity": 1,
                "average_cost": 1,
            }
            for i in range(51)
        ]
        self.assertEqual(
            parse_portfolio_json(file_text(portfolios=[entry]))[0],
            "HOLDING_LIMIT:0",
        )


class FileSizeBoundaries(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def padded_file(self, size):
        text = file_text()
        path = os.path.join(self.folder.name, "portfolios.json")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text + " " * (size - len(text)))
        return path

    def test_empty_file_is_reported(self):
        path = os.path.join(self.folder.name, "portfolios.json")
        open(path, "w").close()
        self.assertEqual(load_portfolios(path)[0], "EMPTY_FILE")

    def test_file_at_the_size_limit_is_loaded(self):
        self.assertEqual(
            load_portfolios(self.padded_file(MAX_FILE_BYTES))[0], "OK"
        )

    def test_file_one_byte_over_the_limit_is_refused(self):
        self.assertEqual(
            load_portfolios(self.padded_file(MAX_FILE_BYTES + 1))[0],
            "FILE_TOO_LARGE",
        )


class SavePortfolioCountBoundaries(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = os.path.join(self.folder.name, "portfolios.json")

    def portfolios(self, count):
        result = {}
        for i in range(count):
            create_portfolio(result, "P" + str(i), "GIA", "GBP", 30)
        return result

    def test_ten_portfolios_are_saved(self):
        self.assertEqual(save_portfolios(self.portfolios(10), self.path), "OK")

    def test_eleven_portfolios_are_refused(self):
        too_many = self.portfolios(10)
        too_many["P10"] = Portfolio("P10", "GIA", "GBP")
        self.assertEqual(
            save_portfolios(too_many, self.path), "TOO_MANY_PORTFOLIOS"
        )


if __name__ == "__main__":
    unittest.main()
