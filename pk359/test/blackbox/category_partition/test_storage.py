"""Black-box tests: category partition.

Tool: unittest. There are three specifications, written in TSL (Test
Specification Language): save_portfolios.txt, load_portfolios.txt and
parse_portfolio_json.txt. The frames are in the .tsl files with the same
names. Each [error] choice gets one frame of its own. The other choices are
combined, and [property] and [if] selectors keep out combinations that make
no sense (for example, holdings in an entry only when the list has an
entry). I made the frames with a short script, not the TSLgenerator tool.
The same script wrote the frame tables below, so the tests and the .tsl
files agree.

An error frame names one error choice. Every other category takes a default
that is valid: a new file in an existing folder, one portfolio with one
holding, a ".json" file of normal size with one portfolio, or a version 1
object with one entry.

save_portfolios: frames 1 to 10 are errors, 11 to 31 save a file.
load_portfolios: frames 1 to 12 are errors, 13 to 18 load a file.
parse_portfolio_json: frames 1 to 13 are errors, 14 to 20 parse the text.

Expected results come from the specification: the codes in the
docstring of each function and the file layout {"version": 1,
"portfolios": [...]}. Frames that save a file check the whole file.
"""

import contextlib
import json
import os
import tempfile
import unittest
from unittest import mock

from investment_assistant.portfolio import (
    Holding, Portfolio, load_portfolios, parse_portfolio_json,
    save_portfolios)

# SAVE_PORTFOLIOS-BEGIN
SAVE_PORTFOLIOS_FRAMES = [
    (1, True, {"Path": "not text"}),
    (2, True, {"Path": "blank"}),
    (3, True, {"Path": "directory"}),
    (4, True, {"Path": "folder missing"}),
    (5, True, {"Path": "read-only file"}),
    (6, True, {"Portfolios": "not a dict"}),
    (7, True, {"Portfolios": "too many"}),
    (8, True, {"Portfolios": "not a Portfolio"}),
    (9, True, {"Portfolios": "key differs"}),
    (10, True, {"Disk": "write fails"}),
    (11, False,
     {"Path": "new file", "Portfolios": "none", "Disk": "write works"}),
    (12, False,
     {"Path": "new file", "Portfolios": "one", "Holdings": "none",
      "Disk": "write works"}),
    (13, False,
     {"Path": "new file", "Portfolios": "one", "Holdings": "one",
      "Disk": "write works"}),
    (14, False,
     {"Path": "new file", "Portfolios": "one", "Holdings": "fifty",
      "Disk": "write works"}),
    (15, False,
     {"Path": "new file", "Portfolios": "several", "Holdings": "none",
      "Disk": "write works"}),
    (16, False,
     {"Path": "new file", "Portfolios": "several", "Holdings": "one",
      "Disk": "write works"}),
    (17, False,
     {"Path": "new file", "Portfolios": "several", "Holdings": "fifty",
      "Disk": "write works"}),
    (18, False,
     {"Path": "existing file", "Portfolios": "none", "Disk": "write works"}),
    (19, False,
     {"Path": "existing file", "Portfolios": "one", "Holdings": "none",
      "Disk": "write works"}),
    (20, False,
     {"Path": "existing file", "Portfolios": "one", "Holdings": "one",
      "Disk": "write works"}),
    (21, False,
     {"Path": "existing file", "Portfolios": "one", "Holdings": "fifty",
      "Disk": "write works"}),
    (22, False,
     {"Path": "existing file", "Portfolios": "several", "Holdings": "none",
      "Disk": "write works"}),
    (23, False,
     {"Path": "existing file", "Portfolios": "several", "Holdings": "one",
      "Disk": "write works"}),
    (24, False,
     {"Path": "existing file", "Portfolios": "several", "Holdings": "fifty",
      "Disk": "write works"}),
    (25, False,
     {"Path": "name only", "Portfolios": "none", "Disk": "write works"}),
    (26, False,
     {"Path": "name only", "Portfolios": "one", "Holdings": "none",
      "Disk": "write works"}),
    (27, False,
     {"Path": "name only", "Portfolios": "one", "Holdings": "one",
      "Disk": "write works"}),
    (28, False,
     {"Path": "name only", "Portfolios": "one", "Holdings": "fifty",
      "Disk": "write works"}),
    (29, False,
     {"Path": "name only", "Portfolios": "several", "Holdings": "none",
      "Disk": "write works"}),
    (30, False,
     {"Path": "name only", "Portfolios": "several", "Holdings": "one",
      "Disk": "write works"}),
    (31, False,
     {"Path": "name only", "Portfolios": "several", "Holdings": "fifty",
      "Disk": "write works"}),
]
# SAVE_PORTFOLIOS-END

# LOAD_PORTFOLIOS-BEGIN
LOAD_PORTFOLIOS_FRAMES = [
    (1, True, {"Path": "not text"}),
    (2, True, {"Path": "blank"}),
    (3, True, {"Path": "not .json"}),
    (4, True, {"Path": "missing file"}),
    (5, True, {"Path": "directory"}),
    (6, True, {"File": "empty"}),
    (7, True, {"File": "too large"}),
    (8, True, {"File": "not UTF-8"}),
    (9, True, {"File": "cannot be read"}),
    (10, True, {"Content": "whitespace only"}),
    (11, True, {"Content": "not JSON"}),
    (12, True, {"Content": "newer version"}),
    (13, False, {"Path": ".json file", "File": "normal", "Content": "none"}),
    (14, False, {"Path": ".json file", "File": "normal", "Content": "one"}),
    (15, False,
     {"Path": ".json file", "File": "normal", "Content": "several"}),
    (16, False, {"Path": ".JSON file", "File": "normal", "Content": "none"}),
    (17, False, {"Path": ".JSON file", "File": "normal", "Content": "one"}),
    (18, False,
     {"Path": ".JSON file", "File": "normal", "Content": "several"}),
]
# LOAD_PORTFOLIOS-END

# PARSE_PORTFOLIO_JSON-BEGIN
PARSE_PORTFOLIO_JSON_FRAMES = [
    (1, True, {"Text": "blank"}),
    (2, True, {"Text": "not JSON"}),
    (3, True, {"Text": "not an object"}),
    (4, True, {"Version": "missing"}),
    (5, True, {"Version": "not a whole number"}),
    (6, True, {"Version": "zero or less"}),
    (7, True, {"Version": "newer"}),
    (8, True, {"List": "not a list"}),
    (9, True, {"List": "too many"}),
    (10, True, {"Entries": "invalid entry"}),
    (11, True, {"Entries": "same name twice"}),
    (12, True, {"Holdings": "invalid holding"}),
    (13, True, {"Holdings": "same symbol twice"}),
    (14, False, {"Text": "object", "Version": "current", "List": "none"}),
    (15, False,
     {"Text": "object", "Version": "current", "List": "one",
      "Entries": "valid", "Holdings": "none"}),
    (16, False,
     {"Text": "object", "Version": "current", "List": "one",
      "Entries": "valid", "Holdings": "one"}),
    (17, False,
     {"Text": "object", "Version": "current", "List": "one",
      "Entries": "valid", "Holdings": "several"}),
    (18, False,
     {"Text": "object", "Version": "current", "List": "several",
      "Entries": "valid", "Holdings": "none"}),
    (19, False,
     {"Text": "object", "Version": "current", "List": "several",
      "Entries": "valid", "Holdings": "one"}),
    (20, False,
     {"Text": "object", "Version": "current", "List": "several",
      "Entries": "valid", "Holdings": "several"}),
]
# PARSE_PORTFOLIO_JSON-END

SAVE_DEFAULT = {"Path": "new file", "Portfolios": "one",
                "Holdings": "one", "Disk": "write works"}
SAVE_ERRORS = {
    ("Path", "not text"): "PATH_INVALID",
    ("Path", "blank"): "PATH_INVALID",
    ("Path", "directory"): "PATH_IS_DIRECTORY",
    ("Path", "folder missing"): "FOLDER_MISSING",
    ("Path", "read-only file"): "READ_ONLY",
    ("Portfolios", "not a dict"): "PORTFOLIOS_INVALID",
    ("Portfolios", "too many"): "TOO_MANY_PORTFOLIOS",
    ("Portfolios", "not a Portfolio"): "PORTFOLIO_INVALID",
    ("Portfolios", "key differs"): "NAME_MISMATCH",
    ("Disk", "write fails"): "WRITE_FAILED",
}
HOLDING_COUNTS = {"none": 0, "one": 1, "fifty": 50}

LOAD_DEFAULT = {"Path": ".json file", "File": "normal", "Content": "one"}
LOAD_ERRORS = {
    ("Path", "not text"): "PATH_INVALID",
    ("Path", "blank"): "PATH_INVALID",
    ("Path", "not .json"): "NOT_JSON_FILE",
    ("Path", "missing file"): "NO_FILE",
    ("Path", "directory"): "PATH_IS_DIRECTORY",
    ("File", "empty"): "EMPTY_FILE",
    ("File", "too large"): "FILE_TOO_LARGE",
    ("File", "not UTF-8"): "NOT_TEXT",
    ("File", "cannot be read"): "READ_FAILED",
    ("Content", "whitespace only"): "EMPTY_FILE",
    ("Content", "not JSON"): "CORRUPT_JSON",
    ("Content", "newer version"): "NEWER_VERSION",
}
LOAD_NAMES = {"none": [], "one": ["Main"],
              "several": ["Main", "Kids", "Pension"]}

PARSE_DEFAULT = {"Text": "object", "Version": "current", "List": "one",
                 "Entries": "valid", "Holdings": "one"}
PARSE_ERRORS = {
    ("Text", "blank"): "EMPTY_FILE",
    ("Text", "not JSON"): "CORRUPT_JSON",
    ("Text", "not an object"): "BAD_FORMAT",
    ("Version", "missing"): "VERSION_MISSING",
    ("Version", "not a whole number"): "VERSION_MISSING",
    ("Version", "zero or less"): "BAD_VERSION",
    ("Version", "newer"): "NEWER_VERSION",
    ("List", "not a list"): "BAD_FORMAT",
    ("List", "too many"): "TOO_MANY_PORTFOLIOS",
    ("Entries", "invalid entry"): "ACCOUNT_TYPE_INVALID:1",
    ("Entries", "same name twice"): "DUPLICATE_NAME:1",
    ("Holdings", "invalid holding"): "QUANTITY_INVALID:0",
    ("Holdings", "same symbol twice"): "DUPLICATE_SYMBOL:0",
}
PARSE_COUNTS = {"none": 0, "one": 1, "several": 3}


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


def expected_file(portfolios):
    """Return the saved layout of a dict of portfolios, written out."""
    return {"version": 1, "portfolios": [
        {"name": p.name, "account_type": p.account_type,
         "base_currency": p.base_currency,
         "holdings": [
             {"symbol": h.symbol, "asset_type": h.asset_type,
              "quantity": h.quantity, "average_cost": h.average_cost}
             for h in p.holdings.values()]}
        for p in portfolios.values()]}


def portfolios_for(choice, holdings):
    """Return the portfolios argument that a Portfolios choice means."""
    count = HOLDING_COUNTS[holdings]
    if choice == "not a dict":
        return [make_portfolio()]
    if choice == "too many":
        return {"P" + str(i): make_portfolio("P" + str(i), count=0)
                for i in range(11)}
    if choice == "not a Portfolio":
        return {"Main": "Main"}
    if choice == "key differs":
        return {"Other": make_portfolio()}
    if choice == "none":
        return {}
    if choice == "one":
        return {"Main": make_portfolio(count=count)}
    return {"Main": make_portfolio("Main", "ISA", count),
            "Kids": make_portfolio("Kids", "JISA", count),
            "Pension": make_portfolio("Pension", "SIPP", count)}


class TestSaveFrames(unittest.TestCase):
    """One test for every frame of save_portfolios.tsl."""

    def path_for(self, folder, choice):
        """Return the path argument that a Path choice means."""
        if choice == "not text":
            return None
        if choice == "blank":
            return "   "
        if choice == "directory":
            return folder
        if choice == "folder missing":
            return os.path.join(folder, "missing", "saved.json")
        if choice in ("read-only file", "existing file"):
            path = os.path.join(folder, "saved.json")
            with open(path, "w") as handle:
                handle.write("old")
            return path
        if choice == "name only":
            return "saved.json"
        return os.path.join(folder, "saved.json")

    def run_frame(self, choices):
        """Run save_portfolios for a frame, return (code, folder file)."""
        chosen = dict(SAVE_DEFAULT)
        chosen.update(choices)
        portfolios = portfolios_for(chosen["Portfolios"], chosen["Holdings"])
        with tempfile.TemporaryDirectory() as folder:
            path = self.path_for(folder, chosen["Path"])
            with contextlib.ExitStack() as stack:
                if chosen["Path"] == "read-only file":
                    stack.enter_context(
                        mock.patch("os.access", return_value=False))
                if chosen["Disk"] == "write fails":
                    stack.enter_context(mock.patch(
                        "investment_assistant.portfolio.open",
                        side_effect=OSError, create=True))
                if chosen["Path"] == "name only":
                    before = os.getcwd()
                    os.chdir(folder)
                    stack.callback(os.chdir, before)
                code = save_portfolios(portfolios, path)
            saved = os.path.join(folder, "saved.json")
            content = None
            if os.path.isfile(saved):
                with open(saved, encoding="utf-8") as handle:
                    content = handle.read()
            leftovers = [name for name in os.listdir(folder)
                         if name.endswith(".tmp")]
        return code, content, leftovers, portfolios

    def test_every_frame(self):
        """Error frames give their code. The others write the whole file."""
        for number, error, choices in SAVE_PORTFOLIOS_FRAMES:
            with self.subTest(frame=number):
                code, content, leftovers, portfolios = self.run_frame(
                    choices)
                if error:
                    key = next(iter(choices.items()))
                    self.assertEqual(SAVE_ERRORS[key], code)
                    if key == ("Path", "read-only file"):
                        self.assertEqual("old", content)
                    if key == ("Disk", "write fails"):
                        self.assertIsNone(content)
                else:
                    self.assertEqual("OK", code)
                    self.assertEqual(
                        expected_file(portfolios), json.loads(content))
                    self.assertEqual([], leftovers)


class TestLoadFrames(unittest.TestCase):
    """One test for every frame of load_portfolios.tsl."""

    def content_for(self, choice):
        """Return the text that a Content choice means."""
        if choice == "whitespace only":
            return " \n "
        if choice == "not JSON":
            return "{oops"
        if choice == "newer version":
            return raw_text(version=2)
        if choice == "none":
            return raw_text(portfolios=[])
        if choice == "one":
            return raw_text()
        return raw_text(portfolios=[
            raw_entry(), raw_entry(name="Kids", account_type="JISA"),
            raw_entry(name="Pension", account_type="SIPP")])

    def file_bytes(self, file_choice, content_choice):
        """Return the bytes that the File and Content choices mean."""
        if file_choice == "empty":
            return b""
        if file_choice == "too large":
            return b" " * 1_000_001
        if file_choice == "not UTF-8":
            return b"\xff\xfe\xfa"
        return self.content_for(content_choice).encode("utf-8")

    def run_frame(self, choices):
        """Run load_portfolios for a frame, return (code, portfolios)."""
        chosen = dict(LOAD_DEFAULT)
        chosen.update(choices)
        data = self.file_bytes(chosen["File"], chosen["Content"])
        with tempfile.TemporaryDirectory() as folder:
            path_choice = chosen["Path"]
            path = None
            if path_choice == "blank":
                path = "  "
            elif path_choice == "directory":
                path = os.path.join(folder, "folder.json")
                os.mkdir(path)
            elif path_choice == "missing file":
                path = os.path.join(folder, "saved.json")
            elif path_choice != "not text":
                name = {"not .json": "saved.txt", ".json file": "saved.json",
                        ".JSON file": "SAVED.JSON"}[path_choice]
                path = os.path.join(folder, name)
                with open(path, "wb") as handle:
                    handle.write(data)
            with contextlib.ExitStack() as stack:
                if chosen["File"] == "cannot be read":
                    stack.enter_context(mock.patch(
                        "investment_assistant.portfolio.open",
                        side_effect=OSError, create=True))
                return load_portfolios(path)

    def test_every_frame(self):
        """Error frames give their code and nothing. The others load."""
        for number, error, choices in LOAD_PORTFOLIOS_FRAMES:
            with self.subTest(frame=number):
                code, portfolios = self.run_frame(choices)
                if error:
                    key = next(iter(choices.items()))
                    self.assertEqual((LOAD_ERRORS[key], {}),
                                     (code, portfolios))
                else:
                    self.assertEqual("OK", code)
                    self.assertEqual(
                        LOAD_NAMES[choices["Content"]], list(portfolios))


class TestParseFrames(unittest.TestCase):
    """One test for every frame of parse_portfolio_json.tsl."""

    def holdings_for(self, choice):
        """Return the stored holdings that a Holdings choice means."""
        if choice == "invalid holding":
            return [raw_holding(quantity=0)]
        if choice == "same symbol twice":
            return [raw_holding(), raw_holding()]
        symbols = ["VUSA", "AAPL", "BP"][:PARSE_COUNTS[choice]]
        return [raw_holding(symbol=symbol) for symbol in symbols]

    def entries_for(self, chosen):
        """Return the stored portfolios that List and Entries mean."""
        holdings = self.holdings_for(chosen["Holdings"])
        if chosen["List"] == "too many":
            return [raw_entry(name="P" + str(i)) for i in range(11)]
        if chosen["Entries"] == "invalid entry":
            return [raw_entry(),
                    raw_entry(name="Other", account_type="PENSION")]
        if chosen["Entries"] == "same name twice":
            return [raw_entry(), raw_entry(name="MAIN")]
        count = PARSE_COUNTS.get(chosen["List"], 1)
        names = ["Main", "Kids", "Pension"][:count]
        return [raw_entry(name=name, holdings=holdings) for name in names]

    def text_for(self, chosen):
        """Return the text that the frame's choices mean."""
        if chosen["Text"] == "blank":
            return "  \n"
        if chosen["Text"] == "not JSON":
            return "{oops"
        if chosen["Text"] == "not an object":
            return "[]"
        data = {"version": 1, "portfolios": self.entries_for(chosen)}
        if chosen["Version"] == "missing":
            del data["version"]
        elif chosen["Version"] == "not a whole number":
            data["version"] = "1"
        elif chosen["Version"] == "zero or less":
            data["version"] = 0
        elif chosen["Version"] == "newer":
            data["version"] = 2
        if chosen["List"] == "not a list":
            data["portfolios"] = "Main"
        return json.dumps(data)

    def test_every_frame(self):
        """Error frames give their code. The others give the portfolios."""
        for number, error, choices in PARSE_PORTFOLIO_JSON_FRAMES:
            with self.subTest(frame=number):
                chosen = dict(PARSE_DEFAULT)
                chosen.update(choices)
                code, portfolios = parse_portfolio_json(
                    self.text_for(chosen))
                if error:
                    key = next(iter(choices.items()))
                    self.assertEqual((PARSE_ERRORS[key], {}),
                                     (code, portfolios))
                else:
                    self.assertEqual("OK", code)
                    count = PARSE_COUNTS[chosen["List"]]
                    self.assertEqual(count, len(portfolios))
                    for portfolio in portfolios.values():
                        self.assertEqual(
                            PARSE_COUNTS[chosen["Holdings"]],
                            len(portfolio.holdings))


if __name__ == "__main__":
    unittest.main()
