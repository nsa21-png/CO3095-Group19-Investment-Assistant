"""Black-box tests: equivalence partitioning.

Tool: unittest. Functions under test (user story #12): portfolio_to_dict,
holding_from_dict, portfolio_from_dict, parse_portfolio_json,
save_portfolios and load_portfolios. Each input is split into classes that
the specification treats alike. There is one test for each class, and each
valid class is also tried with a second value to confirm it is a class.

holding_from_dict(raw)
  raw       V: object          I: not an object
  symbol    V: 1 to 12 of A-Z 0-9 . -
            I: missing, not text, lower case, empty, 13 characters, space
  asset     V: stock, etf, fund, bond, cash, crypto
            I: other text, missing, not text
  quantity  V: number above 0
            I: zero, negative, text, true, NaN, infinity, missing
  cost      the same classes as quantity

portfolio_from_dict(entry)
  entry     V: object          I: not an object
  name      V: 1 to 30 characters, not blank
            I: missing, not text, blank, 31 characters
  account   V: GIA, ISA, SIPP, JISA   I: other text, missing
  currency  V: GBP, USD, EUR          I: other text, missing
  holdings  V: list of 0 to 50        I: missing, not a list, 51
  content   V: valid holdings with different symbols
            I: one invalid holding, the same symbol twice

parse_portfolio_json(text)
  text      V: JSON object
            I: blank, not JSON, JSON that Python cannot decode (a number
               of over 4,300 digits, nesting 100,000 deep), JSON that is
               not an object
  version   V: 1
            I: missing, text, true, decimal, 2 or more, 0 or less
  list      V: list of 0 to 10   I: missing, not a list, 11
  entries   V: valid names that differ
            I: an invalid entry, the same name in a different case

save_portfolios(portfolios, path)
  portfolios V: dict of 0 to 10 portfolios whose keys are their names
             I: not a dict, 11, a value that is not a Portfolio,
                a key that differs from the name
  path       V: new file in a folder that exists, existing file
             I: not text, blank, a directory, folder missing, read-only
  disk       V: write works      I: write fails, path with a null
                                    character

load_portfolios(path)
  path      V: existing .json file (any letter case)
            I: not text, blank, other extension, missing, a directory
  file      V: 1 to 1,000,000 bytes of UTF-8, with or without a byte
               order mark (BOM)
            I: empty, over 1,000,000 bytes, not UTF-8, cannot be read
  content   V: a valid saved file    I: bad content (as in parse)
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


def without(raw, key):
    """Return a copy of a dict with one key removed."""
    return {k: v for k, v in raw.items() if k != key}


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


class TestHoldingFromDict(unittest.TestCase):
    """Classes of holding_from_dict."""

    def test_valid_object_builds_a_holding(self):
        """Valid class: an object with four good fields."""
        code, holding = holding_from_dict(raw_holding())
        self.assertEqual("OK", code)
        self.assertEqual(Holding("VUSA", "etf", 2, 3.5), holding)

    def test_every_asset_type_is_a_valid_class(self):
        """Valid class: each of the six asset types is accepted."""
        for asset_type in ("stock", "etf", "fund", "bond", "cash",
                           "crypto"):
            with self.subTest(asset_type=asset_type):
                code, holding = holding_from_dict(
                    raw_holding(asset_type=asset_type))
                self.assertEqual("OK", code)
                self.assertEqual(asset_type, holding.asset_type)

    def test_valid_symbols_with_digits_dot_and_dash(self):
        """Valid class: symbols of 1 to 12 allowed characters."""
        for symbol in ("A", "BRK-B", "VOD.L", "A1B2C3D4E5F6"):
            with self.subTest(symbol=symbol):
                self.assertEqual(
                    "OK", holding_from_dict(raw_holding(symbol=symbol))[0])

    def test_not_an_object_is_one_invalid_class(self):
        """Invalid class: a number, text, list or None."""
        for raw in (5, "VUSA", [], None):
            with self.subTest(raw=raw):
                self.assertEqual(
                    ("HOLDING_NOT_OBJECT", None), holding_from_dict(raw))

    def test_bad_symbols_are_invalid(self):
        """Invalid classes: not text, lower case, empty, long, space."""
        for symbol in (7, None, "vusa", "", "ABCDEFGHIJKLM", "A B"):
            with self.subTest(symbol=symbol):
                self.assertEqual(
                    ("SYMBOL_INVALID", None),
                    holding_from_dict(raw_holding(symbol=symbol)))

    def test_missing_symbol_is_invalid(self):
        """Invalid class: the symbol key is not there."""
        raw = without(raw_holding(), "symbol")
        self.assertEqual(
            ("SYMBOL_INVALID", None), holding_from_dict(raw))

    def test_bad_asset_types_are_invalid(self):
        """Invalid classes: other text, not text, missing."""
        for asset_type in ("gold", 5, ["stock"]):
            with self.subTest(asset_type=asset_type):
                self.assertEqual(
                    ("ASSET_TYPE_INVALID", None),
                    holding_from_dict(raw_holding(asset_type=asset_type)))
        raw = without(raw_holding(), "asset_type")
        self.assertEqual(
            ("ASSET_TYPE_INVALID", None), holding_from_dict(raw))

    def test_bad_quantities_are_invalid(self):
        """Invalid classes: zero, negative, text, true, NaN, infinity."""
        for quantity in (0, -1, "2", True, float("nan"), float("inf")):
            with self.subTest(quantity=quantity):
                self.assertEqual(
                    ("QUANTITY_INVALID", None),
                    holding_from_dict(raw_holding(quantity=quantity)))
        raw = without(raw_holding(), "quantity")
        self.assertEqual(
            ("QUANTITY_INVALID", None), holding_from_dict(raw))

    def test_bad_costs_are_invalid(self):
        """Invalid classes: the same six, and a missing cost."""
        for cost in (0, -1, "3.5", True, float("nan"), float("inf")):
            with self.subTest(cost=cost):
                self.assertEqual(
                    ("COST_INVALID", None),
                    holding_from_dict(raw_holding(average_cost=cost)))
        raw = without(raw_holding(), "average_cost")
        self.assertEqual(("COST_INVALID", None), holding_from_dict(raw))


class TestPortfolioFromDict(unittest.TestCase):
    """Classes of portfolio_from_dict."""

    def test_valid_entry_builds_a_portfolio(self):
        """Valid class: an object with good fields and one holding."""
        code, portfolio = portfolio_from_dict(raw_entry())
        self.assertEqual("OK", code)
        self.assertEqual("Main", portfolio.name)
        self.assertEqual("ISA", portfolio.account_type)
        self.assertEqual("GBP", portfolio.base_currency)
        self.assertEqual(
            {"VUSA": Holding("VUSA", "etf", 2, 3.5)}, portfolio.holdings)

    def test_name_is_stored_without_outer_spaces(self):
        """Valid class: a name with spaces round it is trimmed."""
        _, portfolio = portfolio_from_dict(raw_entry(name="  Main "))
        self.assertEqual("Main", portfolio.name)

    def test_every_account_type_is_a_valid_class(self):
        """Valid class: the four account types."""
        for account in ("GIA", "ISA", "SIPP", "JISA"):
            with self.subTest(account=account):
                code, portfolio = portfolio_from_dict(
                    raw_entry(account_type=account))
                self.assertEqual(("OK", account),
                                 (code, portfolio.account_type))

    def test_every_currency_is_a_valid_class(self):
        """Valid class: the three currencies."""
        for currency in ("GBP", "USD", "EUR"):
            with self.subTest(currency=currency):
                code, portfolio = portfolio_from_dict(
                    raw_entry(base_currency=currency))
                self.assertEqual(("OK", currency),
                                 (code, portfolio.base_currency))

    def test_not_an_object_is_invalid(self):
        """Invalid class: a number, text, list or None."""
        for entry in (5, "Main", [], None):
            with self.subTest(entry=entry):
                self.assertEqual(
                    ("ENTRY_NOT_OBJECT", None), portfolio_from_dict(entry))

    def test_bad_names_are_invalid(self):
        """Invalid classes: not text, blank, 31 characters."""
        for name in (5, None, "   ", "x" * 31):
            with self.subTest(name=name):
                self.assertEqual(
                    ("NAME_INVALID", None),
                    portfolio_from_dict(raw_entry(name=name)))

    def test_missing_name_is_invalid(self):
        """Invalid class: the name key is not there."""
        self.assertEqual(
            ("NAME_INVALID", None),
            portfolio_from_dict(without(raw_entry(), "name")))

    def test_bad_account_types_are_invalid(self):
        """Invalid classes: other text and missing."""
        self.assertEqual(
            ("ACCOUNT_TYPE_INVALID", None),
            portfolio_from_dict(raw_entry(account_type="PENSION")))
        self.assertEqual(
            ("ACCOUNT_TYPE_INVALID", None),
            portfolio_from_dict(without(raw_entry(), "account_type")))

    def test_bad_currencies_are_invalid(self):
        """Invalid classes: other text and missing."""
        self.assertEqual(
            ("CURRENCY_UNSUPPORTED", None),
            portfolio_from_dict(raw_entry(base_currency="JPY")))
        self.assertEqual(
            ("CURRENCY_UNSUPPORTED", None),
            portfolio_from_dict(without(raw_entry(), "base_currency")))

    def test_holdings_must_be_a_list(self):
        """Invalid classes: missing, text, an object."""
        for holdings in ("VUSA", {"VUSA": raw_holding()}):
            with self.subTest(holdings=holdings):
                self.assertEqual(
                    ("HOLDINGS_INVALID", None),
                    portfolio_from_dict(raw_entry(holdings=holdings)))
        self.assertEqual(
            ("HOLDINGS_INVALID", None),
            portfolio_from_dict(without(raw_entry(), "holdings")))

    def test_empty_list_is_a_valid_class(self):
        """Valid class: no holdings."""
        code, portfolio = portfolio_from_dict(raw_entry(holdings=[]))
        self.assertEqual(("OK", {}), (code, portfolio.holdings))

    def test_fifty_holdings_are_valid_and_fifty_one_are_not(self):
        """Valid class: 50 holdings. Invalid class: 51."""
        fifty = [raw_holding(symbol="S" + str(i)) for i in range(50)]
        code, portfolio = portfolio_from_dict(raw_entry(holdings=fifty))
        self.assertEqual(("OK", 50), (code, len(portfolio.holdings)))
        fifty.append(raw_holding(symbol="S50"))
        self.assertEqual(
            ("HOLDING_LIMIT", None),
            portfolio_from_dict(raw_entry(holdings=fifty)))

    def test_one_invalid_holding_gives_its_code(self):
        """Invalid class: the holding's own code is returned."""
        holdings = [raw_holding(), raw_holding(symbol="AAPL", quantity=0)]
        self.assertEqual(
            ("QUANTITY_INVALID", None),
            portfolio_from_dict(raw_entry(holdings=holdings)))

    def test_same_symbol_twice_is_invalid(self):
        """Invalid class: two holdings with one symbol."""
        holdings = [raw_holding(), raw_holding(quantity=9)]
        self.assertEqual(
            ("DUPLICATE_SYMBOL", None),
            portfolio_from_dict(raw_entry(holdings=holdings)))


class TestParsePortfolioJson(unittest.TestCase):
    """Classes of parse_portfolio_json."""

    def test_valid_text_gives_the_portfolios(self):
        """Valid class: a JSON object with version 1 and one portfolio."""
        code, portfolios = parse_portfolio_json(raw_text())
        self.assertEqual("OK", code)
        self.assertEqual(["Main"], list(portfolios))
        self.assertEqual(
            {"VUSA": Holding("VUSA", "etf", 2, 3.5)},
            portfolios["Main"].holdings)

    def test_blank_text_is_one_class(self):
        """Invalid class: nothing, spaces or only a new line."""
        for text in ("", "   ", "\n"):
            with self.subTest(text=repr(text)):
                self.assertEqual(
                    ("EMPTY_FILE", {}), parse_portfolio_json(text))

    def test_text_that_is_not_json_is_one_class(self):
        """Invalid class: broken JSON."""
        for text in ("{not json", "{", "hello"):
            with self.subTest(text=text):
                self.assertEqual(
                    ("CORRUPT_JSON", {}), parse_portfolio_json(text))

    @unittest.skipUnless(
        hasattr(sys, "get_int_max_str_digits"),
        "needs Python 3.10.7 or newer, which limits numbers to 4,300 digits")
    def test_number_of_over_4300_digits_is_one_class(self):
        """Invalid class: Python refuses to read the number, so the text is
        refused as corrupt instead of raising an error."""
        huge = '{"version": 1, "portfolios": [], "x": ' + "9" * 5000 + "}"
        self.assertEqual(("CORRUPT_JSON", {}), parse_portfolio_json(huge))

    def test_json_nested_100000_deep_is_one_class(self):
        """Invalid class: too deep for Python, so it is refused as corrupt."""
        self.assertEqual(
            ("CORRUPT_JSON", {}), parse_portfolio_json("[" * 100000))

    def test_json_that_is_not_an_object_is_one_class(self):
        """Invalid class: a list, a number or null."""
        for text in ("[]", "5", "null"):
            with self.subTest(text=text):
                self.assertEqual(
                    ("BAD_FORMAT", {}), parse_portfolio_json(text))

    def test_version_that_is_not_a_whole_number(self):
        """Invalid classes: missing, text, true, decimal."""
        self.assertEqual(
            ("VERSION_MISSING", {}),
            parse_portfolio_json(
                json.dumps({"portfolios": []})))
        for version in ("1", True, 1.0):
            with self.subTest(version=version):
                self.assertEqual(
                    ("VERSION_MISSING", {}),
                    parse_portfolio_json(raw_text(version=version)))

    def test_newer_versions_are_one_class(self):
        """Invalid class: 2 and above."""
        for version in (2, 99):
            with self.subTest(version=version):
                self.assertEqual(
                    ("NEWER_VERSION", {}),
                    parse_portfolio_json(raw_text(version=version)))

    def test_versions_below_one_are_one_class(self):
        """Invalid class: 0 and below."""
        for version in (0, -3):
            with self.subTest(version=version):
                self.assertEqual(
                    ("BAD_VERSION", {}),
                    parse_portfolio_json(raw_text(version=version)))

    def test_portfolio_list_that_is_not_a_list(self):
        """Invalid classes: missing, text, an object."""
        self.assertEqual(
            ("BAD_FORMAT", {}),
            parse_portfolio_json(json.dumps({"version": 1})))
        for portfolios in ("Main", {}):
            with self.subTest(portfolios=portfolios):
                self.assertEqual(
                    ("BAD_FORMAT", {}),
                    parse_portfolio_json(
                        raw_text(portfolios=portfolios)))

    def test_empty_list_is_valid(self):
        """Valid class: no portfolios."""
        self.assertEqual(
            ("OK", {}), parse_portfolio_json(raw_text(portfolios=[])))

    def test_ten_portfolios_are_valid_and_eleven_are_not(self):
        """Valid class: 10 portfolios. Invalid class: 11."""
        entries = [raw_entry(name="P" + str(i)) for i in range(10)]
        code, portfolios = parse_portfolio_json(
            raw_text(portfolios=entries))
        self.assertEqual(("OK", 10), (code, len(portfolios)))
        entries.append(raw_entry(name="P10"))
        self.assertEqual(
            ("TOO_MANY_PORTFOLIOS", {}),
            parse_portfolio_json(raw_text(portfolios=entries)))

    def test_invalid_entry_names_its_number(self):
        """Invalid class: the code ends with the entry number."""
        entries = [raw_entry(), raw_entry(name="Other", account_type="X")]
        self.assertEqual(
            ("ACCOUNT_TYPE_INVALID:1", {}),
            parse_portfolio_json(raw_text(portfolios=entries)))

    def test_same_name_in_a_different_case_is_invalid(self):
        """Invalid class: names are compared without letter case."""
        entries = [raw_entry(), raw_entry(name="MAIN")]
        self.assertEqual(
            ("DUPLICATE_NAME:1", {}),
            parse_portfolio_json(raw_text(portfolios=entries)))

    def test_names_that_differ_are_valid(self):
        """Valid class: two portfolios with different names."""
        entries = [raw_entry(), raw_entry(name="Other", account_type="GIA")]
        code, portfolios = parse_portfolio_json(
            raw_text(portfolios=entries))
        self.assertEqual(("OK", ["Main", "Other"]),
                         (code, list(portfolios)))


class TestPortfolioToDict(unittest.TestCase):
    """Classes of portfolio_to_dict: no holdings, one, several."""

    def test_no_holdings(self):
        """Class: an empty portfolio."""
        self.assertEqual(
            {"name": "Main", "account_type": "ISA",
             "base_currency": "GBP", "holdings": []},
            portfolio_to_dict(make_portfolio(count=0)))

    def test_one_holding(self):
        """Class: one holding, with its four fields."""
        self.assertEqual(
            [{"symbol": "S0", "asset_type": "stock", "quantity": 1,
              "average_cost": 2.0}],
            portfolio_to_dict(make_portfolio(count=1))["holdings"])

    def test_several_holdings_keep_their_order(self):
        """Class: three holdings are listed in the order they were added."""
        symbols = [h["symbol"] for h in
                   portfolio_to_dict(make_portfolio(count=3))["holdings"]]
        self.assertEqual(["S0", "S1", "S2"], symbols)


class TestSavePortfolios(TempFolderCase):
    """Classes of save_portfolios."""

    def test_new_file_is_written(self):
        """Valid classes: a dict of portfolios and a new file."""
        portfolios = {"Main": make_portfolio()}
        self.assertEqual(
            "OK", save_portfolios(portfolios, self.path()))
        with open(self.path(), encoding="utf-8") as handle:
            saved = json.load(handle)
        self.assertEqual(
            {"version": 1, "portfolios": [portfolio_to_dict(
                portfolios["Main"])]}, saved)

    def test_existing_file_is_replaced(self):
        """Valid class: a file that is already there."""
        path = self.write("saved.json", "old")
        self.assertEqual("OK", save_portfolios({}, path))
        with open(path, encoding="utf-8") as handle:
            self.assertEqual(
                {"version": 1, "portfolios": []}, json.load(handle))

    def test_no_portfolios_is_valid(self):
        """Valid class: an empty dict."""
        self.assertEqual("OK", save_portfolios({}, self.path()))

    def test_ten_portfolios_are_valid_and_eleven_are_not(self):
        """Valid class: 10 portfolios. Invalid class: 11."""
        portfolios = {
            "P" + str(i): make_portfolio("P" + str(i)) for i in range(10)}
        self.assertEqual("OK", save_portfolios(portfolios, self.path()))
        portfolios["P10"] = make_portfolio("P10")
        self.assertEqual(
            "TOO_MANY_PORTFOLIOS",
            save_portfolios(portfolios, self.path("two.json")))

    def test_path_that_is_not_text(self):
        """Invalid class: None or a number."""
        for path in (None, 5):
            with self.subTest(path=path):
                self.assertEqual("PATH_INVALID", save_portfolios({}, path))

    def test_blank_path(self):
        """Invalid class: empty or spaces."""
        for path in ("", "   "):
            with self.subTest(path=repr(path)):
                self.assertEqual("PATH_INVALID", save_portfolios({}, path))

    def test_portfolios_that_are_not_a_dict(self):
        """Invalid class: a list, None or text."""
        for portfolios in ([make_portfolio()], None, "Main"):
            with self.subTest(portfolios=portfolios):
                self.assertEqual(
                    "PORTFOLIOS_INVALID",
                    save_portfolios(portfolios, self.path()))

    def test_value_that_is_not_a_portfolio(self):
        """Invalid class: a dict value of the wrong type."""
        self.assertEqual(
            "PORTFOLIO_INVALID",
            save_portfolios({"Main": "Main"}, self.path()))

    def test_key_that_differs_from_the_name(self):
        """Invalid class: the key is not the portfolio's name."""
        self.assertEqual(
            "NAME_MISMATCH",
            save_portfolios({"Other": make_portfolio()}, self.path()))

    def test_path_that_is_a_directory(self):
        """Invalid class: the path is a folder."""
        self.assertEqual(
            "PATH_IS_DIRECTORY", save_portfolios({}, self.folder))

    def test_folder_that_does_not_exist(self):
        """Invalid class: the folder part of the path is missing."""
        path = os.path.join(self.folder, "missing", "saved.json")
        self.assertEqual("FOLDER_MISSING", save_portfolios({}, path))

    def test_read_only_file(self):
        """Invalid class: the existing file cannot be written."""
        path = self.write("saved.json", "old")
        with mock.patch("os.access", return_value=False):
            self.assertEqual("READ_ONLY", save_portfolios({}, path))
        with open(path, encoding="utf-8") as handle:
            self.assertEqual("old", handle.read())

    def test_path_with_a_null_character(self):
        """Invalid class: a path the system cannot open."""
        path = os.path.join(self.folder, "a\x00.json")
        self.assertEqual("WRITE_FAILED", save_portfolios({}, path))

    def test_write_that_fails(self):
        """Invalid class: the disk refuses the write."""
        with mock.patch(
                "investment_assistant.portfolio.open",
                side_effect=OSError, create=True):
            self.assertEqual(
                "WRITE_FAILED", save_portfolios({}, self.path()))
        self.assertFalse(os.path.exists(self.path()))


class TestLoadPortfolios(TempFolderCase):
    """Classes of load_portfolios."""

    def test_valid_file_is_loaded(self):
        """Valid classes: a .json file with valid content."""
        path = self.write("saved.json", raw_text())
        code, portfolios = load_portfolios(path)
        self.assertEqual(("OK", ["Main"]), (code, list(portfolios)))

    def test_file_with_a_byte_order_mark_is_valid(self):
        """Valid class: Windows Notepad can add a BOM when it saves."""
        path = self.write("saved.json", b"\xef\xbb\xbf" + raw_text().encode())
        code, portfolios = load_portfolios(path)
        self.assertEqual(("OK", ["Main"]), (code, list(portfolios)))

    def test_extension_in_capitals_is_valid(self):
        """Valid class: .JSON is the same as .json."""
        path = self.write("SAVED.JSON", raw_text())
        self.assertEqual("OK", load_portfolios(path)[0])

    def test_path_that_is_not_text(self):
        """Invalid class: None or a number."""
        for path in (None, 5):
            with self.subTest(path=path):
                self.assertEqual(
                    ("PATH_INVALID", {}), load_portfolios(path))

    def test_blank_path(self):
        """Invalid class: empty or spaces."""
        for path in ("", "  "):
            with self.subTest(path=repr(path)):
                self.assertEqual(
                    ("PATH_INVALID", {}), load_portfolios(path))

    def test_other_extension(self):
        """Invalid class: a file that is not .json."""
        path = self.write("saved.txt", raw_text())
        self.assertEqual(("NOT_JSON_FILE", {}), load_portfolios(path))

    def test_file_that_does_not_exist(self):
        """Class: no file yet, which is not an error on a first run."""
        self.assertEqual(
            ("NO_FILE", {}), load_portfolios(self.path()))

    def test_directory_with_a_json_name(self):
        """Invalid class: the path is a folder."""
        path = self.path("folder.json")
        os.mkdir(path)
        self.assertEqual(
            ("PATH_IS_DIRECTORY", {}), load_portfolios(path))

    def test_empty_file(self):
        """Invalid class: a file of 0 bytes."""
        path = self.write("saved.json", "")
        self.assertEqual(("EMPTY_FILE", {}), load_portfolios(path))

    def test_file_over_the_size_limit(self):
        """Invalid class: more than 1,000,000 bytes."""
        path = self.write("saved.json", b" " * 1_000_001)
        self.assertEqual(("FILE_TOO_LARGE", {}), load_portfolios(path))

    def test_file_that_is_not_utf8(self):
        """Invalid class: bytes that are not valid UTF-8."""
        path = self.write("saved.json", b"\xff\xfe\xfa")
        self.assertEqual(("NOT_TEXT", {}), load_portfolios(path))

    def test_file_that_cannot_be_read(self):
        """Invalid class: the system refuses to open the file."""
        path = self.write("saved.json", raw_text())
        with mock.patch(
                "investment_assistant.portfolio.open",
                side_effect=OSError, create=True):
            self.assertEqual(("READ_FAILED", {}), load_portfolios(path))

    def test_bad_content_gives_the_parser_codes(self):
        """Invalid class: content errors come from parse_portfolio_json."""
        cases = (("  \n", "EMPTY_FILE"), ("{oops", "CORRUPT_JSON"),
                 (raw_text(version=2), "NEWER_VERSION"))
        for content, code in cases:
            with self.subTest(code=code):
                path = self.write("saved.json", content)
                self.assertEqual((code, {}), load_portfolios(path))


class TestSaveThenLoad(TempFolderCase):
    """A valid class of the whole feature: save and load agree."""

    def test_saved_portfolios_load_back_the_same(self):
        """Expected: loading gives back the same portfolios."""
        portfolios = {"Main": make_portfolio(count=3),
                      "Kids": make_portfolio("Kids", "JISA", 0)}
        self.assertEqual("OK", save_portfolios(portfolios, self.path()))
        self.assertEqual(
            ("OK", portfolios), load_portfolios(self.path()))


if __name__ == "__main__":
    unittest.main()
