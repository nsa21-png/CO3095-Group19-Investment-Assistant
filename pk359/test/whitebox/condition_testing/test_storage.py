"""White-box tests: condition testing.

Tool: unittest. Every simple condition inside a compound decision is made
true and false on its own, while the other conditions are held so that
this one decides the result. Branch coverage only needs the whole decision
to take both values. Here each part must do so. Functions under test (user
story #12): holding_from_dict, portfolio_from_dict, parse_portfolio_json,
save_portfolios, load_portfolios, with is_positive_number (used by
holding_from_dict).

Compound decisions and their conditions (a, b, c from left to right):

holding_from_dict   symbol is bad:   a symbol is not text
                                     b symbol does not fit the pattern
                    quantity, cost:  is_positive_number (see below)
is_positive_number  a is a number   b is not a bool   c is finite
                    d is above 0
portfolio_from_dict name is bad:     a name is not text
                                     b name is blank
                                     c name is over 30 characters
parse_portfolio_json version is bad: a version is not a whole number
                                     b version is a bool
save_portfolios     path is bad:     a path is not text   b path is blank
                    folder missing:  a folder part is not empty
                                     b folder does not exist
                    read-only:       a file exists
                                     b file cannot be written
load_portfolios     path is bad:     a path is not text   b path is blank

Each table row is (condition, outcome, input, expected). A condition that
sits behind another one in "or" or "and" is only reached when the earlier
conditions let it run, so its rows keep those earlier conditions in the
state that lets it run.
"""

import json
import os
import tempfile
import unittest
from unittest import mock

from investment_assistant.portfolio import (
    Portfolio, holding_from_dict, is_positive_number, load_portfolios,
    parse_portfolio_json, portfolio_from_dict, save_portfolios)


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
        """Write text to a file in the folder, return its path."""
        path = self.path(name)
        with open(path, "w") as handle:
            handle.write(content)
        return path


# Condition, outcome, symbol, expected code.
SYMBOL_ROWS = [
    ("a symbol is not text", True, 7, "SYMBOL_INVALID"),
    ("a symbol is not text", False, "VUSA", "OK"),
    ("b symbol does not fit", True, "vusa", "SYMBOL_INVALID"),
    ("b symbol does not fit", False, "VUSA", "OK"),
]

# Condition, outcome, quantity, expected result of is_positive_number.
POSITIVE_ROWS = [
    ("a is a number", False, "2", False),
    ("a is a number", True, 2, True),
    ("b is not a bool", False, True, False),
    ("b is not a bool", True, 2, True),
    ("c is finite", False, float("inf"), False),
    ("c is finite", True, 2, True),
    ("d is above 0", False, 0, False),
    ("d is above 0", True, 0.5, True),
]

# Condition, outcome, name, expected code.
NAME_ROWS = [
    ("a name is not text", True, 5, "NAME_INVALID"),
    ("a name is not text", False, "Main", "OK"),
    ("b name is blank", True, "   ", "NAME_INVALID"),
    ("b name is blank", False, "Main", "OK"),
    ("c name is over 30", True, "x" * 31, "NAME_INVALID"),
    ("c name is over 30", False, "x" * 30, "OK"),
]

# Condition, outcome, version, expected code.
VERSION_ROWS = [
    ("a not a whole number", True, "1", "VERSION_MISSING"),
    ("a not a whole number", False, 1, "OK"),
    ("b is a bool", True, True, "VERSION_MISSING"),
    ("b is a bool", False, 1, "OK"),
]


class TestHoldingConditions(unittest.TestCase):
    """Conditions of holding_from_dict and is_positive_number."""

    def test_symbol_conditions(self):
        """Each part of the symbol check is true and false on its own."""
        for condition, outcome, symbol, expected in SYMBOL_ROWS:
            with self.subTest(condition=condition, outcome=outcome):
                code, _ = holding_from_dict(raw_holding(symbol=symbol))
                self.assertEqual(expected, code)

    def test_second_symbol_condition_runs_only_after_the_first(self):
        """b is not reached when a is true (a text value is needed)."""
        self.assertEqual(
            "SYMBOL_INVALID",
            holding_from_dict(raw_holding(symbol=None))[0])

    def test_single_condition_decisions_both_ways(self):
        """Decisions with one condition: object, type, cost."""
        cases = [
            ("raw is an object", raw_holding(), "OK"),
            ("raw is not an object", 3, "HOLDING_NOT_OBJECT"),
            ("asset type known", raw_holding(asset_type="cash"), "OK"),
            ("asset type unknown", raw_holding(asset_type="gold"),
             "ASSET_TYPE_INVALID"),
            ("cost is good", raw_holding(average_cost=0.01), "OK"),
            ("cost is bad", raw_holding(average_cost=0), "COST_INVALID"),
        ]
        for label, raw, expected in cases:
            with self.subTest(label):
                self.assertEqual(expected, holding_from_dict(raw)[0])

    def test_positive_number_conditions(self):
        """Each of the four parts decides the result on its own."""
        for condition, outcome, value, expected in POSITIVE_ROWS:
            with self.subTest(condition=condition, outcome=outcome):
                self.assertEqual(expected, is_positive_number(value))

    def test_quantity_and_cost_use_the_same_check(self):
        """A bool is refused for both and a number is accepted for both."""
        self.assertEqual(
            "QUANTITY_INVALID",
            holding_from_dict(raw_holding(quantity=True))[0])
        self.assertEqual(
            "COST_INVALID",
            holding_from_dict(raw_holding(average_cost=True))[0])
        self.assertEqual("OK", holding_from_dict(raw_holding())[0])


class TestPortfolioConditions(unittest.TestCase):
    """Conditions of portfolio_from_dict."""

    def test_name_conditions(self):
        """Each of the three parts of the name check, true and false."""
        for condition, outcome, name, expected in NAME_ROWS:
            with self.subTest(condition=condition, outcome=outcome):
                code, _ = portfolio_from_dict(raw_entry(name=name))
                self.assertEqual(expected, code)

    def test_length_is_counted_before_spaces_are_removed(self):
        """c uses the name as stored: 31 with one space is refused."""
        self.assertEqual(
            "NAME_INVALID",
            portfolio_from_dict(raw_entry(name=" " + "x" * 30))[0])

    def test_blank_check_runs_only_for_text(self):
        """b needs a: None is stopped by a before .strip() can fail."""
        self.assertEqual(
            "NAME_INVALID", portfolio_from_dict(raw_entry(name=None))[0])

    def test_simple_conditions_both_ways(self):
        """Conditions with one part: account, currency, list, limit."""
        holdings_50 = [raw_holding(symbol="S" + str(i)) for i in range(50)]
        cases = [
            ("entry is an object", raw_entry(), "OK"),
            ("entry is not an object", None, "ENTRY_NOT_OBJECT"),
            ("holding is good", raw_entry(), "OK"),
            ("holding is bad", raw_entry(holdings=[{}]), "SYMBOL_INVALID"),
            ("account type known", raw_entry(account_type="SIPP"), "OK"),
            ("account type unknown", raw_entry(account_type="x"),
             "ACCOUNT_TYPE_INVALID"),
            ("currency known", raw_entry(base_currency="EUR"), "OK"),
            ("currency unknown", raw_entry(base_currency="x"),
             "CURRENCY_UNSUPPORTED"),
            ("holdings is a list", raw_entry(holdings=[]), "OK"),
            ("holdings is not a list", raw_entry(holdings=()),
             "HOLDINGS_INVALID"),
            ("50 holdings", raw_entry(holdings=holdings_50), "OK"),
            ("51 holdings", raw_entry(
                holdings=holdings_50 + [raw_holding(symbol="S50")]),
             "HOLDING_LIMIT"),
        ]
        for label, entry, expected in cases:
            with self.subTest(label):
                self.assertEqual(expected, portfolio_from_dict(entry)[0])

    def test_symbol_seen_before_both_ways(self):
        """The duplicate check is true for a repeat and false otherwise."""
        repeat = [raw_holding(), raw_holding(asset_type="bond")]
        other = [raw_holding(), raw_holding(symbol="AAPL")]
        self.assertEqual(
            "DUPLICATE_SYMBOL",
            portfolio_from_dict(raw_entry(holdings=repeat))[0])
        self.assertEqual(
            "OK", portfolio_from_dict(raw_entry(holdings=other))[0])


class TestParseConditions(unittest.TestCase):
    """Conditions of parse_portfolio_json."""

    def test_version_conditions(self):
        """Each part of the version check, true and false on its own."""
        for condition, outcome, version, expected in VERSION_ROWS:
            with self.subTest(condition=condition, outcome=outcome):
                code, _ = parse_portfolio_json(raw_text(version=version))
                self.assertEqual(expected, code)

    def test_missing_version_makes_a_true(self):
        """a is also true when the key is missing (get gives None)."""
        text = json.dumps({"portfolios": []})
        self.assertEqual(
            ("VERSION_MISSING", {}), parse_portfolio_json(text))

    def test_decimal_version_makes_a_true(self):
        """a is true for 1.0 because a float is not an int."""
        self.assertEqual(
            ("VERSION_MISSING", {}),
            parse_portfolio_json(raw_text(version=1.0)))

    def test_simple_conditions_both_ways(self):
        """Conditions with one part, each true and false."""
        ten = [raw_entry(name="P" + str(i)) for i in range(10)]
        cases = [
            ("text is blank", "\n", "EMPTY_FILE"),
            ("text is not blank", "{", "CORRUPT_JSON"),
            ("data is not an object", "[1]", "BAD_FORMAT"),
            ("entry is bad", raw_text(portfolios=[5]),
             "ENTRY_NOT_OBJECT:0"),
            ("data is an object", raw_text(), "OK"),
            ("version above 1", raw_text(version=3), "NEWER_VERSION"),
            ("version not above 1", raw_text(version=1), "OK"),
            ("version below 1", raw_text(version=-1), "BAD_VERSION"),
            ("version not below 1", raw_text(version=1), "OK"),
            ("list is not a list", raw_text(portfolios=None),
             "BAD_FORMAT"),
            ("list is a list", raw_text(portfolios=[]), "OK"),
            ("11 entries", raw_text(
                portfolios=ten + [raw_entry(name="P10")]),
             "TOO_MANY_PORTFOLIOS"),
            ("10 entries", raw_text(portfolios=ten), "OK"),
            ("name seen before", raw_text(
                portfolios=[raw_entry(), raw_entry()]),
             "DUPLICATE_NAME:1"),
            ("name not seen before", raw_text(
                portfolios=[raw_entry(), raw_entry(name="Other")]), "OK"),
        ]
        for label, text, expected in cases:
            with self.subTest(label):
                self.assertEqual(expected, parse_portfolio_json(text)[0])


class TestSaveConditions(TempFolderCase):
    """Conditions of save_portfolios."""

    def test_path_conditions(self):
        """a (not text) and b (blank) each decide the result alone."""
        cases = [("a true", None, "PATH_INVALID"),
                 ("a false, b true", "  ", "PATH_INVALID"),
                 ("a false, b false", self.path(), "OK")]
        for label, path, expected in cases:
            with self.subTest(label):
                self.assertEqual(expected, save_portfolios({}, path))

    def test_simple_conditions_both_ways(self):
        """Dict, size, type and name checks, each true and false."""
        main = Portfolio("Main", "ISA", "GBP")
        eleven = {"P" + str(i): Portfolio("P" + str(i), "ISA", "GBP")
                  for i in range(11)}
        ten = dict(list(eleven.items())[:10])
        cases = [
            ("is a dict", {}, "OK"),
            ("is not a dict", [], "PORTFOLIOS_INVALID"),
            ("11 portfolios", eleven, "TOO_MANY_PORTFOLIOS"),
            ("10 portfolios", ten, "OK"),
            ("is a Portfolio", {"Main": main}, "OK"),
            ("is not a Portfolio", {"Main": None}, "PORTFOLIO_INVALID"),
            ("key is the name", {"Main": main}, "OK"),
            ("key is not the name", {"Other": main}, "NAME_MISMATCH"),
        ]
        for label, portfolios, expected in cases:
            with self.subTest(label):
                self.assertEqual(
                    expected,
                    save_portfolios(portfolios, self.path("x.json")))

    def test_write_condition(self):
        """The write raises OSError (true) or works (false)."""
        with mock.patch("investment_assistant.portfolio.open",
                        side_effect=OSError, create=True):
            self.assertEqual(
                "WRITE_FAILED", save_portfolios({}, self.path()))
        self.assertEqual("OK", save_portfolios({}, self.path()))

    def test_directory_condition(self):
        """The path is a directory (true) or a file path (false)."""
        self.assertEqual(
            "PATH_IS_DIRECTORY", save_portfolios({}, self.folder))
        self.assertEqual("OK", save_portfolios({}, self.path()))

    def test_folder_conditions(self):
        """a (folder part is not empty) and b (folder is missing)."""
        before = os.getcwd()
        os.chdir(self.folder)
        self.addCleanup(os.chdir, before)
        missing = os.path.join(self.folder, "nope", "saved.json")
        cases = [("a false (name only)", "name.json", "OK"),
                 ("a true, b true", missing, "FOLDER_MISSING"),
                 ("a true, b false", self.path(), "OK")]
        for label, path, expected in cases:
            with self.subTest(label):
                self.assertEqual(expected, save_portfolios({}, path))

    def test_read_only_conditions(self):
        """a (file exists) and b (file cannot be written)."""
        existing = self.write("old.json", "old")
        with mock.patch("os.access", return_value=False):
            self.assertEqual(
                "OK", save_portfolios({}, self.path("new.json")))
            self.assertEqual("READ_ONLY", save_portfolios({}, existing))
        self.assertEqual("OK", save_portfolios({}, existing))


class TestLoadConditions(TempFolderCase):
    """Conditions of load_portfolios."""

    def test_path_conditions(self):
        """a (not text) and b (blank) each decide the result alone."""
        cases = [("a true", 5, "PATH_INVALID"),
                 ("a false, b true", " ", "PATH_INVALID"),
                 ("a false, b false", self.path(), "NO_FILE")]
        for label, path, expected in cases:
            with self.subTest(label):
                self.assertEqual(expected, load_portfolios(path)[0])

    def test_extension_condition_both_ways(self):
        """.json, .JSON and .Json pass and other endings do not."""
        for name, expected in (("a.json", "OK"), ("a.JSON", "OK"),
                               ("a.Json", "OK"), ("a.jsonx", "NOT_JSON_FILE"),
                               ("json", "NOT_JSON_FILE")):
            with self.subTest(name=name):
                path = self.write(name, raw_text())
                self.assertEqual(expected, load_portfolios(path)[0])

    def test_exists_and_directory_conditions(self):
        """Missing, a directory and a file, each decided on its own."""
        directory = self.path("d.json")
        os.mkdir(directory)
        self.assertEqual("NO_FILE", load_portfolios(self.path())[0])
        self.assertEqual(
            "PATH_IS_DIRECTORY", load_portfolios(directory)[0])
        self.assertEqual(
            "OK", load_portfolios(self.write("f.json", raw_text()))[0])

    def test_size_conditions(self):
        """0 bytes, 1 byte, 1,000,000 bytes and 1,000,001 bytes."""
        cases = [(b"", "EMPTY_FILE"), (b" ", "EMPTY_FILE"),
                 (b" " * 1_000_000, "EMPTY_FILE"),
                 (b" " * 1_000_001, "FILE_TOO_LARGE")]
        for data, expected in cases:
            with self.subTest(size=len(data)):
                path = self.path("s.json")
                with open(path, "wb") as handle:
                    handle.write(data)
                self.assertEqual(expected, load_portfolios(path)[0])

    def test_read_error_conditions(self):
        """A decoding error and an OS error each have their own code."""
        path = self.path("r.json")
        with open(path, "wb") as handle:
            handle.write(b"\xff\xfe")
        self.assertEqual("NOT_TEXT", load_portfolios(path)[0])
        path = self.write("ok.json", raw_text())
        with mock.patch("investment_assistant.portfolio.open",
                        side_effect=OSError, create=True):
            self.assertEqual("READ_FAILED", load_portfolios(path)[0])


if __name__ == "__main__":
    unittest.main()
