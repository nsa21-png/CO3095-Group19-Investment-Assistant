"""White-box testing, technique: statement coverage.

Tool: unittest, with coverage.py to measure. Functions under test:
portfolio_to_dict, holding_from_dict, portfolio_from_dict,
parse_portfolio_json, save_portfolios and load_portfolios (user story #12).
There is a test for each return statement, so every statement in these
functions runs at least once.
"""

import json
import os
import tempfile
import unittest
from unittest import mock

from investment_assistant.portfolio import (
    Portfolio,
    add_holding,
    create_portfolio,
    holding_from_dict,
    load_portfolios,
    parse_portfolio_json,
    portfolio_from_dict,
    portfolio_to_dict,
    save_portfolios,
)


def holding(**changes):
    raw = {
        "symbol": "VUSA",
        "asset_type": "etf",
        "quantity": 2,
        "average_cost": 3.5,
    }
    raw.update(changes)
    return raw


def entry(**changes):
    raw = {
        "name": "Main",
        "account_type": "ISA",
        "base_currency": "GBP",
        "holdings": [holding()],
    }
    raw.update(changes)
    return raw


def text(**changes):
    raw = {"version": 1, "portfolios": [entry()]}
    raw.update(changes)
    return json.dumps(raw)


class HoldingFromDictStatements(unittest.TestCase):
    def test_not_an_object(self):
        self.assertEqual(holding_from_dict(5), ("HOLDING_NOT_OBJECT", None))

    def test_symbol_invalid(self):
        self.assertEqual(
            holding_from_dict(holding(symbol="no good"))[0], "SYMBOL_INVALID"
        )

    def test_symbol_not_text(self):
        self.assertEqual(
            holding_from_dict(holding(symbol=7))[0], "SYMBOL_INVALID"
        )

    def test_asset_type_invalid(self):
        self.assertEqual(
            holding_from_dict(holding(asset_type="gold"))[0],
            "ASSET_TYPE_INVALID",
        )

    def test_quantity_invalid(self):
        self.assertEqual(
            holding_from_dict(holding(quantity=-1))[0], "QUANTITY_INVALID"
        )

    def test_cost_invalid(self):
        self.assertEqual(
            holding_from_dict(holding(average_cost="free"))[0], "COST_INVALID"
        )

    def test_valid_holding(self):
        code, built = holding_from_dict(holding())
        self.assertEqual(
            (code, built.symbol, built.quantity, built.average_cost),
            ("OK", "VUSA", 2, 3.5),
        )


class PortfolioFromDictStatements(unittest.TestCase):
    def test_not_an_object(self):
        self.assertEqual(portfolio_from_dict([]), ("ENTRY_NOT_OBJECT", None))

    def test_name_invalid(self):
        self.assertEqual(
            portfolio_from_dict(entry(name=" "))[0], "NAME_INVALID"
        )

    def test_account_type_invalid(self):
        self.assertEqual(
            portfolio_from_dict(entry(account_type="XYZ"))[0],
            "ACCOUNT_TYPE_INVALID",
        )

    def test_currency_unsupported(self):
        self.assertEqual(
            portfolio_from_dict(entry(base_currency="JPY"))[0],
            "CURRENCY_UNSUPPORTED",
        )

    def test_holdings_not_a_list(self):
        self.assertEqual(
            portfolio_from_dict(entry(holdings="none"))[0], "HOLDINGS_INVALID"
        )

    def test_holding_limit(self):
        many = [holding(symbol="S" + str(i)) for i in range(51)]
        self.assertEqual(
            portfolio_from_dict(entry(holdings=many))[0], "HOLDING_LIMIT"
        )

    def test_bad_holding_is_reported(self):
        self.assertEqual(
            portfolio_from_dict(entry(holdings=[holding(quantity=0)]))[0],
            "QUANTITY_INVALID",
        )

    def test_duplicate_symbol(self):
        self.assertEqual(
            portfolio_from_dict(entry(holdings=[holding(), holding()]))[0],
            "DUPLICATE_SYMBOL",
        )

    def test_valid_portfolio(self):
        code, built = portfolio_from_dict(entry(name=" Main "))
        self.assertEqual(
            (code, built.name, list(built.holdings)), ("OK", "Main", ["VUSA"])
        )


class ParseStatements(unittest.TestCase):
    def test_empty_text(self):
        self.assertEqual(parse_portfolio_json("  \n"), ("EMPTY_FILE", {}))

    def test_corrupt_json(self):
        self.assertEqual(
            parse_portfolio_json("{not json"), ("CORRUPT_JSON", {})
        )

    def test_top_level_not_an_object(self):
        self.assertEqual(parse_portfolio_json("[1, 2]"), ("BAD_FORMAT", {}))

    def test_version_missing(self):
        self.assertEqual(
            parse_portfolio_json(json.dumps({"portfolios": []})),
            ("VERSION_MISSING", {}),
        )

    def test_version_newer(self):
        self.assertEqual(
            parse_portfolio_json(text(version=9)), ("NEWER_VERSION", {})
        )

    def test_version_too_old(self):
        self.assertEqual(
            parse_portfolio_json(text(version=0)), ("BAD_VERSION", {})
        )

    def test_portfolios_not_a_list(self):
        self.assertEqual(
            parse_portfolio_json(text(portfolios={})), ("BAD_FORMAT", {})
        )

    def test_too_many_portfolios(self):
        many = [entry(name="P" + str(i)) for i in range(11)]
        self.assertEqual(
            parse_portfolio_json(text(portfolios=many)),
            ("TOO_MANY_PORTFOLIOS", {}),
        )

    def test_bad_entry_names_its_position(self):
        self.assertEqual(
            parse_portfolio_json(
                text(portfolios=[entry(), entry(name="B", account_type="XYZ")])
            ),
            ("ACCOUNT_TYPE_INVALID:1", {}),
        )

    def test_duplicate_name_ignoring_case(self):
        self.assertEqual(
            parse_portfolio_json(
                text(portfolios=[entry(), entry(name="MAIN")])
            ),
            ("DUPLICATE_NAME:1", {}),
        )

    def test_valid_text(self):
        code, portfolios = parse_portfolio_json(text())
        self.assertEqual((code, list(portfolios)), ("OK", ["Main"]))


class SaveAndLoadStatements(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = os.path.join(self.folder.name, "portfolios.json")
        self.portfolios = {}
        create_portfolio(self.portfolios, "Main", "GIA", "GBP", 30)
        add_holding(self.portfolios["Main"], "VUSA", "etf", 10, 50.0)

    def test_portfolio_to_dict(self):
        self.assertEqual(
            portfolio_to_dict(self.portfolios["Main"]),
            {
                "name": "Main",
                "account_type": "GIA",
                "base_currency": "GBP",
                "holdings": [
                    {
                        "symbol": "VUSA",
                        "asset_type": "etf",
                        "quantity": 10,
                        "average_cost": 50.0,
                    }
                ],
            },
        )

    def test_save_path_invalid(self):
        self.assertEqual(save_portfolios(self.portfolios, ""), "PATH_INVALID")

    def test_save_portfolios_invalid(self):
        self.assertEqual(save_portfolios([], self.path), "PORTFOLIOS_INVALID")

    def test_save_too_many(self):
        many = {
            "P" + str(i): Portfolio("P" + str(i), "GIA", "GBP")
            for i in range(11)
        }
        self.assertEqual(
            save_portfolios(many, self.path), "TOO_MANY_PORTFOLIOS"
        )

    def test_save_not_a_portfolio(self):
        self.assertEqual(
            save_portfolios({"Main": "text"}, self.path), "PORTFOLIO_INVALID"
        )

    def test_save_name_mismatch(self):
        self.assertEqual(
            save_portfolios({"Other": self.portfolios["Main"]}, self.path),
            "NAME_MISMATCH",
        )

    def test_save_path_is_a_directory(self):
        self.assertEqual(
            save_portfolios(self.portfolios, self.folder.name),
            "PATH_IS_DIRECTORY",
        )

    def test_save_folder_missing(self):
        missing = os.path.join(self.folder.name, "nope", "portfolios.json")
        self.assertEqual(
            save_portfolios(self.portfolios, missing), "FOLDER_MISSING"
        )

    def test_save_read_only_file(self):
        open(self.path, "w").close()
        with mock.patch(
            "investment_assistant.portfolio.os.access", return_value=False
        ):
            self.assertEqual(
                save_portfolios(self.portfolios, self.path), "READ_ONLY"
            )

    def test_save_write_failure(self):
        with mock.patch(
            "investment_assistant.portfolio.os.replace",
            side_effect=OSError("disk full"),
        ):
            self.assertEqual(
                save_portfolios(self.portfolios, self.path), "WRITE_FAILED"
            )

    def test_save_then_load_returns_the_same_portfolios(self):
        self.assertEqual(save_portfolios(self.portfolios, self.path), "OK")
        code, loaded = load_portfolios(self.path)
        self.assertEqual(code, "OK")
        self.assertEqual(loaded, self.portfolios)

    def test_load_path_invalid(self):
        self.assertEqual(load_portfolios(None), ("PATH_INVALID", {}))

    def test_load_not_a_json_file(self):
        self.assertEqual(
            load_portfolios("portfolios.txt"), ("NOT_JSON_FILE", {})
        )

    def test_load_missing_file_is_a_first_run(self):
        self.assertEqual(load_portfolios(self.path), ("NO_FILE", {}))

    def test_load_path_is_a_directory(self):
        folder_named_json = os.path.join(self.folder.name, "data.json")
        os.mkdir(folder_named_json)
        self.assertEqual(
            load_portfolios(folder_named_json), ("PATH_IS_DIRECTORY", {})
        )

    def test_load_empty_file(self):
        open(self.path, "w").close()
        self.assertEqual(load_portfolios(self.path), ("EMPTY_FILE", {}))

    def test_load_file_too_large(self):
        with open(self.path, "w") as handle:
            handle.write(" " * 1_000_001)
        self.assertEqual(load_portfolios(self.path), ("FILE_TOO_LARGE", {}))

    def test_load_file_that_is_not_text(self):
        with open(self.path, "wb") as handle:
            handle.write(b"\xff\xfe\x00\x80")
        self.assertEqual(load_portfolios(self.path), ("NOT_TEXT", {}))

    def test_load_read_failure(self):
        save_portfolios(self.portfolios, self.path)
        with mock.patch("builtins.open", side_effect=OSError("denied")):
            self.assertEqual(load_portfolios(self.path), ("READ_FAILED", {}))


if __name__ == "__main__":
    unittest.main()
