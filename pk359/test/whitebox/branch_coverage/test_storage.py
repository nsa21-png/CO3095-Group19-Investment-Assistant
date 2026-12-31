"""White-box tests: branch coverage.

Tool: unittest, with coverage.py (branch mode) to measure. Functions under
test (user story #12): portfolio_to_dict, holding_from_dict,
portfolio_from_dict, parse_portfolio_json, save_portfolios and
load_portfolios. There is one test for each outcome (true or false) of
every decision, so every branch runs. D numbers are the decisions of one
function, counted from the top. Loops count as decisions: true means the
body runs, false means the loop ends.

holding_from_dict    D1 raw is not an object      D2 symbol is bad
                     D3 asset type is unknown     D4 quantity is bad
                     D5 cost is bad
portfolio_from_dict  D1 entry is not an object    D2 name is bad
                     D3 account type is unknown   D4 currency is unknown
                     D5 holdings is not a list    D6 more than 50 holdings
                     D7 loop over holdings        D8 a holding is bad
                     D9 symbol seen already
parse_portfolio_json D1 text is blank             D2 JSON cannot be decoded
                     D3 not an object             D4 version not a number
                     D5 version above 1           D6 version below 1
                     D7 list is not a list        D8 more than 10 entries
                     D9 loop over entries         D10 an entry is bad
                     D11 name seen already
save_portfolios      D1 path is bad               D2 not a dict
                     D3 more than 10              D4 loop over portfolios
                     D5 not a Portfolio           D6 key is not the name
                     D7 path is a directory       D8 folder is missing
                     D9 file is read-only         D10 write raises OSError
load_portfolios      D1 path is bad               D2 not .json
                     D3 file does not exist       D4 path is a directory
                     D5 size is 0                 D6 size is too large
                     D7 read raises an error (UnicodeDecodeError, OSError)
portfolio_to_dict    D1 loop over holdings
"""

import json
import os
import sys
import tempfile
import unittest
from unittest import mock

from investment_assistant.portfolio import (
    Holding, Portfolio, holding_from_dict, load_portfolios,
    parse_portfolio_json, portfolio_from_dict, portfolio_to_dict,
    save_portfolios)


def raw_holding(**changes):
    """Return a valid stored holding, with any fields changed."""
    raw = {"symbol": "VUSA", "asset_type": "etf", "quantity": 2,
           "average_cost": 3.5}
    raw.update(changes)
    return raw


def raw_entry(**changes):
    """Return a valid stored portfolio, with any fields changed."""
    raw = {"name": "Main", "account_type": "ISA", "base_currency": "GBP",
           "holdings": [raw_holding()]}
    raw.update(changes)
    return raw


def raw_text(**changes):
    """Return the text of a valid saved file, with any fields changed."""
    raw = {"version": 1, "portfolios": [raw_entry()]}
    raw.update(changes)
    return json.dumps(raw)


def make_portfolio(name="Main", account="ISA", count=1):
    """Return a GBP portfolio with count holdings named S0, S1, ..."""
    portfolio = Portfolio(name, account, "GBP")
    for i in range(count):
        symbol = "S" + str(i)
        portfolio.holdings[symbol] = Holding(symbol, "stock", 1, 2.0)
    return portfolio


class TempFolderCase(unittest.TestCase):
    """Gives each test a new empty folder."""

    def setUp(self):
        """Make the folder and remove it after the test."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    def path(self, name="saved.json"):
        """Return a path inside the folder."""
        return os.path.join(self.folder, name)

    def write(self, name, content):
        """Write text or bytes to a file in the folder, return its path."""
        path = self.path(name)
        mode = "wb" if isinstance(content, bytes) else "w"
        with open(path, mode) as handle:
            handle.write(content)
        return path


class TestHoldingFromDictBranches(unittest.TestCase):
    """Both outcomes of D1 to D5."""

    def test_d1_true_not_an_object(self):
        """D1 true: returns HOLDING_NOT_OBJECT."""
        self.assertEqual(("HOLDING_NOT_OBJECT", None), holding_from_dict([]))

    def test_d2_true_bad_symbol(self):
        """D1 false, D2 true: returns SYMBOL_INVALID."""
        self.assertEqual(
            "SYMBOL_INVALID",
            holding_from_dict(raw_holding(symbol="x y"))[0])

    def test_d3_true_unknown_asset_type(self):
        """D2 false, D3 true: returns ASSET_TYPE_INVALID."""
        self.assertEqual(
            "ASSET_TYPE_INVALID",
            holding_from_dict(raw_holding(asset_type="gold"))[0])

    def test_d4_true_bad_quantity(self):
        """D3 false, D4 true: returns QUANTITY_INVALID."""
        self.assertEqual(
            "QUANTITY_INVALID",
            holding_from_dict(raw_holding(quantity=0))[0])

    def test_d5_true_bad_cost(self):
        """D4 false, D5 true: returns COST_INVALID."""
        self.assertEqual(
            "COST_INVALID",
            holding_from_dict(raw_holding(average_cost=0))[0])

    def test_all_false_builds_the_holding(self):
        """D1 to D5 false: returns OK and the holding."""
        self.assertEqual(
            ("OK", Holding("VUSA", "etf", 2, 3.5)),
            holding_from_dict(raw_holding()))


class TestPortfolioFromDictBranches(unittest.TestCase):
    """Both outcomes of D1 to D9."""

    def test_d1_true_not_an_object(self):
        """D1 true: returns ENTRY_NOT_OBJECT."""
        self.assertEqual(
            ("ENTRY_NOT_OBJECT", None), portfolio_from_dict("Main"))

    def test_d2_true_bad_name(self):
        """D1 false, D2 true: returns NAME_INVALID."""
        self.assertEqual(
            "NAME_INVALID", portfolio_from_dict(raw_entry(name=" "))[0])

    def test_d3_true_unknown_account_type(self):
        """D2 false, D3 true: returns ACCOUNT_TYPE_INVALID."""
        self.assertEqual(
            "ACCOUNT_TYPE_INVALID",
            portfolio_from_dict(raw_entry(account_type="X"))[0])

    def test_d4_true_unknown_currency(self):
        """D3 false, D4 true: returns CURRENCY_UNSUPPORTED."""
        self.assertEqual(
            "CURRENCY_UNSUPPORTED",
            portfolio_from_dict(raw_entry(base_currency="JPY"))[0])

    def test_d5_true_holdings_not_a_list(self):
        """D4 false, D5 true: returns HOLDINGS_INVALID."""
        self.assertEqual(
            "HOLDINGS_INVALID",
            portfolio_from_dict(raw_entry(holdings=None))[0])

    def test_d6_true_too_many_holdings(self):
        """D5 false, D6 true: returns HOLDING_LIMIT."""
        holdings = [raw_holding(symbol="S" + str(i)) for i in range(51)]
        self.assertEqual(
            "HOLDING_LIMIT",
            portfolio_from_dict(raw_entry(holdings=holdings))[0])

    def test_d7_false_no_holdings(self):
        """D6 false, D7 false at once: the loop body never runs."""
        code, portfolio = portfolio_from_dict(raw_entry(holdings=[]))
        self.assertEqual(("OK", {}), (code, portfolio.holdings))

    def test_d8_true_bad_holding(self):
        """D7 true, D8 true: returns the holding's code."""
        self.assertEqual(
            ("QUANTITY_INVALID", None),
            portfolio_from_dict(
                raw_entry(holdings=[raw_holding(quantity=-1)])))

    def test_d9_true_symbol_seen_already(self):
        """D8 false, D9 true on the second holding: DUPLICATE_SYMBOL."""
        self.assertEqual(
            ("DUPLICATE_SYMBOL", None),
            portfolio_from_dict(
                raw_entry(holdings=[raw_holding(), raw_holding()])))

    def test_d7_true_d9_false_then_loop_ends(self):
        """D8 false, D9 false, then D7 false: two holdings are added."""
        holdings = [raw_holding(), raw_holding(symbol="AAPL")]
        code, portfolio = portfolio_from_dict(raw_entry(holdings=holdings))
        self.assertEqual(("OK", ["VUSA", "AAPL"]),
                         (code, list(portfolio.holdings)))


class TestParseBranches(unittest.TestCase):
    """Both outcomes of D1 to D11."""

    def test_d1_true_blank_text(self):
        """D1 true: returns EMPTY_FILE."""
        self.assertEqual(("EMPTY_FILE", {}), parse_portfolio_json(" "))

    def test_d2_true_broken_json(self):
        """D1 false, D2 true: returns CORRUPT_JSON."""
        self.assertEqual(("CORRUPT_JSON", {}), parse_portfolio_json("{"))

    @unittest.skipUnless(
        hasattr(sys, "get_int_max_str_digits"),
        "needs Python 3.10.7 or newer, which limits numbers to 4,300 digits")
    def test_d2_true_for_a_number_that_is_too_long(self):
        """D2 true through ValueError (over 4,300 digits)."""
        text = '{"version": ' + "9" * 5000 + "}"
        self.assertEqual(("CORRUPT_JSON", {}), parse_portfolio_json(text))

    def test_d2_true_for_nesting_that_is_too_deep(self):
        """D2 true through RecursionError (100,000 levels)."""
        self.assertEqual(
            ("CORRUPT_JSON", {}), parse_portfolio_json("[" * 100000))

    def test_d3_true_not_an_object(self):
        """D2 false, D3 true: returns BAD_FORMAT."""
        self.assertEqual(("BAD_FORMAT", {}), parse_portfolio_json("[]"))

    def test_d4_true_version_not_a_number(self):
        """D3 false, D4 true: returns VERSION_MISSING."""
        self.assertEqual(
            ("VERSION_MISSING", {}),
            parse_portfolio_json(raw_text(version="1")))

    def test_d5_true_version_above_one(self):
        """D4 false, D5 true: returns NEWER_VERSION."""
        self.assertEqual(
            ("NEWER_VERSION", {}),
            parse_portfolio_json(raw_text(version=2)))

    def test_d6_true_version_below_one(self):
        """D5 false, D6 true: returns BAD_VERSION."""
        self.assertEqual(
            ("BAD_VERSION", {}), parse_portfolio_json(raw_text(version=0)))

    def test_d7_true_list_not_a_list(self):
        """D6 false, D7 true: returns BAD_FORMAT."""
        self.assertEqual(
            ("BAD_FORMAT", {}),
            parse_portfolio_json(raw_text(portfolios="x")))

    def test_d8_true_too_many_entries(self):
        """D7 false, D8 true: returns TOO_MANY_PORTFOLIOS."""
        entries = [raw_entry(name="P" + str(i)) for i in range(11)]
        self.assertEqual(
            ("TOO_MANY_PORTFOLIOS", {}),
            parse_portfolio_json(raw_text(portfolios=entries)))

    def test_d9_false_no_entries(self):
        """D8 false, D9 false at once: the loop body never runs."""
        self.assertEqual(
            ("OK", {}), parse_portfolio_json(raw_text(portfolios=[])))

    def test_d10_true_bad_entry(self):
        """D9 true, D10 true: the code ends with the entry number."""
        self.assertEqual(
            ("NAME_INVALID:0", {}),
            parse_portfolio_json(
                raw_text(portfolios=[raw_entry(name="")])))

    def test_d11_true_name_seen_already(self):
        """D10 false, D11 true on the second entry: DUPLICATE_NAME:1."""
        entries = [raw_entry(), raw_entry(name="main")]
        self.assertEqual(
            ("DUPLICATE_NAME:1", {}),
            parse_portfolio_json(raw_text(portfolios=entries)))

    def test_d9_true_d11_false_then_loop_ends(self):
        """D10 false, D11 false, then D9 false: two entries are added."""
        entries = [raw_entry(), raw_entry(name="Other")]
        code, portfolios = parse_portfolio_json(
            raw_text(portfolios=entries))
        self.assertEqual(("OK", ["Main", "Other"]),
                         (code, list(portfolios)))


class TestSaveBranches(TempFolderCase):
    """Both outcomes of D1 to D10."""

    def test_d1_true_bad_path(self):
        """D1 true: returns PATH_INVALID."""
        self.assertEqual("PATH_INVALID", save_portfolios({}, ""))

    def test_d2_true_not_a_dict(self):
        """D1 false, D2 true: returns PORTFOLIOS_INVALID."""
        self.assertEqual(
            "PORTFOLIOS_INVALID", save_portfolios([], self.path()))

    def test_d3_true_too_many(self):
        """D2 false, D3 true: returns TOO_MANY_PORTFOLIOS."""
        portfolios = {"P" + str(i): make_portfolio("P" + str(i), count=0)
                      for i in range(11)}
        self.assertEqual(
            "TOO_MANY_PORTFOLIOS", save_portfolios(portfolios, self.path()))

    def test_d5_true_not_a_portfolio(self):
        """D4 true, D5 true: returns PORTFOLIO_INVALID."""
        self.assertEqual(
            "PORTFOLIO_INVALID",
            save_portfolios({"Main": 5}, self.path()))

    def test_d6_true_key_is_not_the_name(self):
        """D5 false, D6 true: returns NAME_MISMATCH."""
        self.assertEqual(
            "NAME_MISMATCH",
            save_portfolios({"Other": make_portfolio()}, self.path()))

    def test_d7_true_path_is_a_directory(self):
        """D3 false, D4 false (no portfolios), D7 true."""
        self.assertEqual(
            "PATH_IS_DIRECTORY", save_portfolios({}, self.folder))

    def test_d8_true_folder_is_missing(self):
        """D7 false, D8 true: returns FOLDER_MISSING."""
        path = os.path.join(self.folder, "nope", "saved.json")
        self.assertEqual("FOLDER_MISSING", save_portfolios({}, path))

    def test_d9_true_file_is_read_only(self):
        """D8 false, D9 true: returns READ_ONLY."""
        path = self.write("saved.json", "old")
        with mock.patch("os.access", return_value=False):
            self.assertEqual("READ_ONLY", save_portfolios({}, path))

    def test_d10_true_write_raises(self):
        """D9 false, D10 true: returns WRITE_FAILED."""
        with mock.patch("investment_assistant.portfolio.open",
                        side_effect=OSError, create=True):
            self.assertEqual(
                "WRITE_FAILED", save_portfolios({}, self.path()))

    def test_d10_true_for_a_path_with_a_null_character(self):
        """D10 true through ValueError: returns WRITE_FAILED."""
        path = os.path.join(self.folder, "a\x00.json")
        self.assertEqual("WRITE_FAILED", save_portfolios({}, path))

    def test_d4_true_then_false_all_false_saves(self):
        """D4 true, D5 false, D6 false, then D4 false, D10 false: OK."""
        portfolios = {"Main": make_portfolio(), "Kids": make_portfolio(
            "Kids", "JISA")}
        self.assertEqual("OK", save_portfolios(portfolios, self.path()))
        with open(self.path(), encoding="utf-8") as handle:
            names = [p["name"] for p in json.load(handle)["portfolios"]]
        self.assertEqual(["Main", "Kids"], names)


class TestLoadBranches(TempFolderCase):
    """Both outcomes of D1 to D7."""

    def test_d1_true_bad_path(self):
        """D1 true: returns PATH_INVALID."""
        self.assertEqual(("PATH_INVALID", {}), load_portfolios(None))

    def test_d2_true_not_json(self):
        """D1 false, D2 true: returns NOT_JSON_FILE."""
        self.assertEqual(
            ("NOT_JSON_FILE", {}), load_portfolios(self.path("a.txt")))

    def test_d3_true_no_file(self):
        """D2 false, D3 true: returns NO_FILE."""
        self.assertEqual(("NO_FILE", {}), load_portfolios(self.path()))

    def test_d4_true_directory(self):
        """D3 false, D4 true: returns PATH_IS_DIRECTORY."""
        path = self.path("folder.json")
        os.mkdir(path)
        self.assertEqual(("PATH_IS_DIRECTORY", {}), load_portfolios(path))

    def test_d5_true_empty_file(self):
        """D4 false, D5 true: returns EMPTY_FILE."""
        path = self.write("saved.json", "")
        self.assertEqual(("EMPTY_FILE", {}), load_portfolios(path))

    def test_d6_true_file_too_large(self):
        """D5 false, D6 true: returns FILE_TOO_LARGE."""
        path = self.write("saved.json", b" " * 1_000_001)
        self.assertEqual(("FILE_TOO_LARGE", {}), load_portfolios(path))

    def test_d7_false_for_a_file_that_starts_with_a_bom(self):
        """D7 false: a byte order mark is skipped when the file is read."""
        path = self.write(
            "saved.json", b"\xef\xbb\xbf" + raw_text().encode("utf-8"))
        self.assertEqual("OK", load_portfolios(path)[0])

    def test_d7_true_unicode_error(self):
        """D6 false, D7 true (UnicodeDecodeError): returns NOT_TEXT."""
        path = self.write("saved.json", b"\xff\xfe\xfa")
        self.assertEqual(("NOT_TEXT", {}), load_portfolios(path))

    def test_d7_true_os_error(self):
        """D7 true (OSError): returns READ_FAILED."""
        path = self.write("saved.json", raw_text())
        with mock.patch("investment_assistant.portfolio.open",
                        side_effect=OSError, create=True):
            self.assertEqual(("READ_FAILED", {}), load_portfolios(path))

    def test_d7_false_file_is_read_and_parsed(self):
        """D1 to D7 all false: the text goes to parse_portfolio_json."""
        path = self.write("saved.json", raw_text())
        code, portfolios = load_portfolios(path)
        self.assertEqual(("OK", ["Main"]), (code, list(portfolios)))


class TestPortfolioToDictBranches(unittest.TestCase):
    """Both outcomes of the loop D1."""

    def test_d1_false_no_holdings(self):
        """D1 false at once: holdings is an empty list."""
        self.assertEqual(
            [], portfolio_to_dict(make_portfolio(count=0))["holdings"])

    def test_d1_true_then_false_holdings_are_listed(self):
        """D1 true twice, then false: two holdings are listed."""
        holdings = portfolio_to_dict(make_portfolio(count=2))["holdings"]
        self.assertEqual(["S0", "S1"], [h["symbol"] for h in holdings])


if __name__ == "__main__":
    unittest.main()
