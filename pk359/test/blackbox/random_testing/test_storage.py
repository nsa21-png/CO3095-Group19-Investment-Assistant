"""Black-box tests: random testing.

Tool: unittest with Python's random module. Inputs are generated from a
fixed seed, so every run is the same. The tests check properties that must
hold for every input, not single expected values. Functions under test
(user story #12): holding_from_dict, portfolio_from_dict,
parse_portfolio_json, save_portfolios and load_portfolios.

Properties:
  1. A valid stored holding or portfolio is built with the same values.
  2. No input, however odd, raises an exception: the result is always a
     code from the known list.
  3. When the code is not OK the portfolios are empty (or the holding is
     None).
  4. When the code is OK the result obeys the rules: unique names, at
     most 10 portfolios, at most 50 holdings, positive numbers.
  5. Saving then loading gives back the same portfolios, and saving that
     result again writes the same bytes.
  6. A saved file that is cut short is never accepted.
  7. Random bytes in a file never make load_portfolios raise.
"""

import json
import math
import os
import random
import string
import tempfile
import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, holding_from_dict, load_portfolios,
    parse_portfolio_json, portfolio_from_dict, save_portfolios)

SEED = 3592
RUNS = 300
ASSET_TYPES = ["stock", "etf", "fund", "bond", "cash", "crypto"]
ACCOUNT_TYPES = ["GIA", "ISA", "SIPP", "JISA"]
CURRENCIES = ["GBP", "USD", "EUR"]
SYMBOL_CHARACTERS = string.ascii_uppercase + string.digits + ".-"
ODD_VALUES = [
    None, True, False, 0, -1, 1, 2, 3.5, -2.5, 1e308, "", " ", "abc",
    "VUSA", "GBP", "ISA", "stock", [], {}, [1], {"a": 1}, float("nan"),
    float("inf")]
HOLDING_CODES = {
    "OK", "HOLDING_NOT_OBJECT", "SYMBOL_INVALID", "ASSET_TYPE_INVALID",
    "QUANTITY_INVALID", "COST_INVALID"}
ENTRY_CODES = HOLDING_CODES | {
    "ENTRY_NOT_OBJECT", "NAME_INVALID", "ACCOUNT_TYPE_INVALID",
    "CURRENCY_UNSUPPORTED", "HOLDINGS_INVALID", "HOLDING_LIMIT",
    "DUPLICATE_SYMBOL"}
PARSE_CODES = {
    "OK", "EMPTY_FILE", "CORRUPT_JSON", "BAD_FORMAT", "VERSION_MISSING",
    "NEWER_VERSION", "BAD_VERSION", "TOO_MANY_PORTFOLIOS"}
LOAD_CODES = PARSE_CODES | {
    "PATH_INVALID", "NOT_JSON_FILE", "NO_FILE", "PATH_IS_DIRECTORY",
    "FILE_TOO_LARGE", "NOT_TEXT", "READ_FAILED"}
SAVE_CODES = {
    "OK", "PATH_INVALID", "PORTFOLIOS_INVALID", "TOO_MANY_PORTFOLIOS",
    "PORTFOLIO_INVALID", "NAME_MISMATCH", "PATH_IS_DIRECTORY",
    "FOLDER_MISSING", "READ_ONLY", "WRITE_FAILED"}


def base_code(code):
    """Return a code without its ':entry number' ending."""
    return code.split(":")[0]


class TestRandom(unittest.TestCase):
    """Property checks on randomly generated inputs."""

    def setUp(self):
        """Start every test from the same seed, in a new empty folder."""
        self.random = random.Random(SEED)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    def number(self, low=0.01, high=5000):
        """Return a random number above 0 with at most 4 decimal places."""
        return round(self.random.uniform(low, high), 4) or low

    def symbol(self):
        """Return a random valid symbol of 1 to 12 characters."""
        length = self.random.randint(1, 12)
        return "".join(self.random.choice(SYMBOL_CHARACTERS)
                       for _ in range(length))

    def raw_holding(self):
        """Return a random valid stored holding."""
        return {"symbol": self.symbol(),
                "asset_type": self.random.choice(ASSET_TYPES),
                "quantity": self.number(0.001),
                "average_cost": self.number()}

    def raw_entry(self, name=None, holdings=None):
        """Return a random valid stored portfolio."""
        if holdings is None:
            symbols = {self.symbol() for _ in range(self.random.randint(
                0, 8))}
            holdings = []
            for symbol in symbols:
                holding = self.raw_holding()
                holding["symbol"] = symbol
                holdings.append(holding)
        if name is None:
            length = self.random.randint(1, 30)
            name = "".join(self.random.choice(string.ascii_letters + "  ")
                           for _ in range(length)).strip() or "A"
        return {"name": name,
                "account_type": self.random.choice(ACCOUNT_TYPES),
                "base_currency": self.random.choice(CURRENCIES),
                "holdings": holdings}

    def odd(self):
        """Return a random value of any of many types."""
        return self.random.choice(ODD_VALUES)

    def damage(self, raw):
        """Return a copy of a dict with one field set to an odd value."""
        raw = dict(raw)
        key = self.random.choice(sorted(raw))
        if self.random.random() < 0.2:
            del raw[key]
        else:
            raw[key] = self.odd()
        return raw

    def make_portfolios(self, count):
        """Return a dict of random Portfolio objects with unique names."""
        portfolios = {}
        while len(portfolios) < count:
            entry = self.raw_entry()
            if entry["name"].lower() in {k.lower() for k in portfolios}:
                continue
            code, portfolio = portfolio_from_dict(entry)
            self.assertEqual("OK", code)
            portfolios[portfolio.name] = portfolio
        return portfolios

    def path(self, name):
        """Return a path inside the test folder."""
        return os.path.join(self.folder, name)

    # holding_from_dict

    def test_valid_holding_is_built_with_the_same_values(self):
        """Property 1: every field comes through unchanged."""
        for _ in range(RUNS):
            raw = self.raw_holding()
            with self.subTest(raw=raw):
                code, holding = holding_from_dict(raw)
                self.assertEqual("OK", code)
                self.assertEqual(
                    Holding(raw["symbol"], raw["asset_type"],
                            raw["quantity"], raw["average_cost"]),
                    holding)

    def test_damaged_holding_never_raises_and_follows_the_rules(self):
        """Properties 2 to 4 for holding_from_dict."""
        for _ in range(RUNS):
            raw = self.damage(self.raw_holding())
            with self.subTest(raw=raw):
                code, holding = holding_from_dict(raw)
                self.assertIn(code, HOLDING_CODES)
                if code != "OK":
                    self.assertIsNone(holding)
                    continue
                self.assertEqual(raw["symbol"], holding.symbol)
                self.assertGreater(holding.quantity, 0)
                self.assertGreater(holding.average_cost, 0)
                self.assertTrue(math.isfinite(holding.quantity))
                self.assertTrue(math.isfinite(holding.average_cost))

    def test_anything_that_is_not_an_object_is_refused(self):
        """Property 2: odd values that are not dicts give one code."""
        for _ in range(RUNS):
            value = self.odd()
            if isinstance(value, dict):
                continue
            with self.subTest(value=value):
                self.assertEqual(
                    ("HOLDING_NOT_OBJECT", None), holding_from_dict(value))
                self.assertEqual(
                    ("ENTRY_NOT_OBJECT", None), portfolio_from_dict(value))

    # portfolio_from_dict

    def test_valid_portfolio_is_built_with_the_same_values(self):
        """Property 1: name (trimmed), types and holdings come through."""
        for _ in range(RUNS):
            raw = self.raw_entry()
            with self.subTest(name=raw["name"]):
                code, portfolio = portfolio_from_dict(raw)
                self.assertEqual("OK", code)
                self.assertEqual(raw["name"].strip(), portfolio.name)
                self.assertEqual(raw["account_type"], portfolio.account_type)
                self.assertEqual(
                    raw["base_currency"], portfolio.base_currency)
                self.assertEqual(
                    sorted(h["symbol"] for h in raw["holdings"]),
                    sorted(portfolio.holdings))

    def test_damaged_portfolio_never_raises_and_follows_the_rules(self):
        """Properties 2 to 4 for portfolio_from_dict."""
        for _ in range(RUNS):
            raw = self.damage(self.raw_entry())
            with self.subTest(raw=raw):
                code, portfolio = portfolio_from_dict(raw)
                self.assertIn(code, ENTRY_CODES)
                if code != "OK":
                    self.assertIsNone(portfolio)
                    continue
                self.assertNotEqual("", portfolio.name.strip())
                self.assertLessEqual(len(portfolio.holdings), 50)
                for key, holding in portfolio.holdings.items():
                    self.assertEqual(key, holding.symbol)

    def test_damaged_holding_inside_a_portfolio_gives_its_code(self):
        """Property 3: the holding's code comes back, with no portfolio."""
        for _ in range(RUNS):
            holdings = [self.raw_holding() for _ in range(3)]
            holdings[self.random.randint(0, 2)] = {"symbol": "OK1"}
            with self.subTest(holdings=holdings):
                code, portfolio = portfolio_from_dict(
                    self.raw_entry(holdings=holdings))
                self.assertIn(code, HOLDING_CODES | {"DUPLICATE_SYMBOL"})
                self.assertNotEqual("OK", code)
                self.assertIsNone(portfolio)

    # parse_portfolio_json

    def test_random_text_never_raises(self):
        """Properties 2 and 3: any text gives a code and no portfolios."""
        alphabet = string.printable + "\u00e9\u20ac"
        for _ in range(RUNS):
            text = "".join(self.random.choice(alphabet)
                           for _ in range(self.random.randint(0, 60)))
            with self.subTest(text=text):
                code, portfolios = parse_portfolio_json(text)
                self.assertIn(base_code(code), PARSE_CODES | ENTRY_CODES)
                self.assertNotEqual("OK", code)
                self.assertEqual({}, portfolios)

    def test_random_json_structures_never_raise(self):
        """Properties 2 to 4: damaged files give a code or valid data."""
        for _ in range(RUNS):
            data = {"version": 1, "portfolios": [
                self.raw_entry(name="P" + str(i))
                for i in range(self.random.randint(0, 4))]}
            for _ in range(self.random.randint(0, 2)):
                if self.random.random() < 0.5:
                    data = self.damage(data)
                elif data.get("portfolios") and isinstance(
                        data["portfolios"], list):
                    index = self.random.randrange(len(data["portfolios"]))
                    data["portfolios"][index] = self.damage(
                        data["portfolios"][index])
            with self.subTest(data=data):
                code, portfolios = parse_portfolio_json(json.dumps(data))
                self.assertIn(base_code(code), PARSE_CODES | ENTRY_CODES
                              | {"DUPLICATE_NAME"})
                if code != "OK":
                    self.assertEqual({}, portfolios)
                    continue
                names = [name.lower() for name in portfolios]
                self.assertEqual(len(names), len(set(names)))
                self.assertLessEqual(len(portfolios), 10)

    def test_code_depends_on_the_version_number(self):
        """Property 4: 1 is accepted, above 1 is newer, below 1 is bad."""
        for _ in range(RUNS):
            version = self.random.randint(-1000, 1000)
            with self.subTest(version=version):
                code, _ = parse_portfolio_json(json.dumps(
                    {"version": version, "portfolios": []}))
                if version == 1:
                    self.assertEqual("OK", code)
                elif version > 1:
                    self.assertEqual("NEWER_VERSION", code)
                else:
                    self.assertEqual("BAD_VERSION", code)

    def test_code_depends_on_the_number_of_portfolios(self):
        """Property 4: up to 10 portfolios are accepted, more are not."""
        for _ in range(RUNS):
            count = self.random.randint(0, 15)
            entries = [self.raw_entry(name="P" + str(i))
                       for i in range(count)]
            with self.subTest(count=count):
                code, portfolios = parse_portfolio_json(json.dumps(
                    {"version": 1, "portfolios": entries}))
                if count <= 10:
                    self.assertEqual(("OK", count), (code, len(portfolios)))
                else:
                    self.assertEqual(("TOO_MANY_PORTFOLIOS", {}),
                                     (code, portfolios))

    def test_entry_number_in_the_code_is_the_first_bad_entry(self):
        """Property 3: the number after the colon is the bad entry."""
        for _ in range(RUNS):
            count = self.random.randint(1, 8)
            bad = self.random.randrange(count)
            entries = [self.raw_entry(name="P" + str(i))
                       for i in range(count)]
            entries[bad]["account_type"] = "PENSION"
            with self.subTest(count=count, bad=bad):
                code, portfolios = parse_portfolio_json(json.dumps(
                    {"version": 1, "portfolios": entries}))
                self.assertEqual(
                    ("ACCOUNT_TYPE_INVALID:" + str(bad), {}),
                    (code, portfolios))

    def test_a_name_in_two_letter_cases_is_refused(self):
        """Property 4: names are unique when letter case is ignored."""
        for _ in range(RUNS):
            name = "".join(self.random.choice(string.ascii_lowercase)
                           for _ in range(self.random.randint(1, 10)))
            other = "".join(self.random.choice([c, c.upper()])
                            for c in name)
            if other == name:
                other = name.upper()
            entries = [self.raw_entry(name=name),
                       self.raw_entry(name=other)]
            with self.subTest(name=name, other=other):
                self.assertEqual(
                    ("DUPLICATE_NAME:1", {}),
                    parse_portfolio_json(json.dumps(
                        {"version": 1, "portfolios": entries})))

    # save_portfolios and load_portfolios

    def test_save_then_load_gives_back_the_same_portfolios(self):
        """Property 5: the round trip loses nothing."""
        for run in range(100):
            portfolios = self.make_portfolios(self.random.randint(0, 10))
            path = self.path("run" + str(run) + ".json")
            with self.subTest(run=run):
                self.assertEqual("OK", save_portfolios(portfolios, path))
                self.assertEqual(("OK", portfolios), load_portfolios(path))

    def test_saving_a_loaded_file_writes_the_same_bytes(self):
        """Property 5: save, load, save again gives an identical file."""
        for run in range(50):
            portfolios = self.make_portfolios(self.random.randint(0, 6))
            first, second = self.path("a.json"), self.path("b.json")
            with self.subTest(run=run):
                save_portfolios(portfolios, first)
                _, loaded = load_portfolios(first)
                save_portfolios(loaded, second)
                with open(first, "rb") as one, open(second, "rb") as two:
                    self.assertEqual(one.read(), two.read())

    def test_a_cut_short_file_is_never_accepted(self):
        """Property 6: any part of a saved file is refused."""
        portfolios = self.make_portfolios(3)
        path = self.path("full.json")
        save_portfolios(portfolios, path)
        with open(path, "rb") as handle:
            data = handle.read()
        for _ in range(RUNS):
            cut = self.random.randrange(len(data))
            short = self.path("short.json")
            with open(short, "wb") as handle:
                handle.write(data[:cut])
            with self.subTest(cut=cut):
                code, loaded = load_portfolios(short)
                self.assertIn(code, {"EMPTY_FILE", "CORRUPT_JSON",
                                     "NOT_TEXT"})
                self.assertEqual({}, loaded)

    def test_random_bytes_in_a_file_never_raise(self):
        """Properties 2, 3 and 7: any bytes give a known code."""
        for run in range(RUNS):
            data = bytes(self.random.randrange(256)
                         for _ in range(self.random.randint(0, 80)))
            path = self.path("noise.json")
            with open(path, "wb") as handle:
                handle.write(data)
            with self.subTest(run=run):
                code, portfolios = load_portfolios(path)
                self.assertIn(base_code(code), LOAD_CODES | ENTRY_CODES)
                self.assertNotEqual("OK", code)
                self.assertEqual({}, portfolios)

    def test_odd_paths_never_raise(self):
        """Property 2: any value as a path gives a known code."""
        before = os.getcwd()
        os.chdir(self.folder)
        self.addCleanup(os.chdir, before)
        for _ in range(RUNS):
            value = self.odd()
            with self.subTest(path=value):
                code, portfolios = load_portfolios(value)
                self.assertIn(code, LOAD_CODES)
                self.assertEqual({}, portfolios)
                self.assertIn(save_portfolios({}, value), SAVE_CODES)

    def test_odd_portfolios_never_raise_and_write_nothing(self):
        """Properties 2 and 3: a bad dict gives a code and no file."""
        for run in range(RUNS):
            portfolios = self.make_portfolios(self.random.randint(0, 3))
            if portfolios and self.random.random() < 0.5:
                key = self.random.choice(sorted(portfolios))
                portfolios[key] = self.odd()
            elif self.random.random() < 0.5:
                portfolios = self.odd()
            path = self.path("out" + str(run) + ".json")
            with self.subTest(run=run):
                code = save_portfolios(portfolios, path)
                self.assertIn(code, SAVE_CODES)
                if code != "OK":
                    self.assertFalse(os.path.exists(path))
                    self.assertFalse(os.path.exists(path + ".tmp"))


if __name__ == "__main__":
    unittest.main()
