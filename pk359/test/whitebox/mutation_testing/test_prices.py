"""White-box tests: mutation testing (user story #14).

Tool: unittest. Each mutant is a copy of one of the three functions with
one small fault, made with these operators: ROR relational operator
replacement, COR conditional operator replacement, AOR arithmetic operator
replacement, UOI unary operator insertion or removal, SVR scalar variable
replacement, CRP constant replacement and MCD method call deletion (taking
.strip(), .lower() or .upper() out of an expression). A mutant is killed
when at least one test input gives a different result from the original.

Mutation score = killed / (total - equivalent). The score is checked by
test_every_mutant_is_killed, and the equivalent mutants (which no input
can tell apart from the original) are listed in EQUIVALENT with the reason.
"""

import inspect
import os
import shutil
import tempfile
import unittest
from unittest import mock

from investment_assistant import portfolio as portfolio_module
from investment_assistant.portfolio import Holding, Portfolio

# Number, function, operator, original code, mutated code.
MUTANTS = [
    (1, "update_prices", "ROR", "portfolio is None",
     "portfolio is not None"),
    (2, "update_prices", "UOI", "not isinstance(prices, dict)",
     "isinstance(prices, dict)"),
    (3, "update_prices", "COR", "not isinstance(prices, dict) or not prices",
     "not isinstance(prices, dict) and not prices"),
    (4, "update_prices", "UOI", "or not prices:", "or prices:"),
    (5, "update_prices", "ROR", 'code == "NOT_HELD" and',
     'code != "NOT_HELD" and'),
    (6, "update_prices", "COR", 'code == "NOT_HELD" and skip_unknown',
     'code == "NOT_HELD" or skip_unknown'),
    (7, "update_prices", "UOI", "and skip_unknown:",
     "and not skip_unknown:"),
    (8, "update_prices", "ROR", "if code != OK:", "if code == OK:"),
    (9, "update_prices", "ROR", 'holding.asset_type == "cash"',
     'holding.asset_type != "cash"'),
    (10, "update_prices", "UOI", "not is_finite_number(price) or",
     "is_finite_number(price) or"),
    (11, "update_prices", "COR", "not is_finite_number(price) or",
     "not is_finite_number(price) and"),
    (12, "update_prices", "ROR", "price <= 0", "price < 0"),
    (13, "update_prices", "ROR", "price <= 0", "price >= 0"),
    (14, "update_prices", "CRP", "price <= 0", "price <= 1"),
    (15, "update_prices", "ROR", "holding.symbol in clean",
     "holding.symbol not in clean"),
    (16, "update_prices", "SVR", "holding.symbol in clean",
     "raw_symbol in clean"),
    (17, "update_prices", "SVR", "clean[holding.symbol] = price",
     "clean[raw_symbol] = price"),
    (18, "update_prices", "SVR", "clean[holding.symbol] = price",
     "clean[holding.symbol] = 1"),
    (19, "update_prices", "SVR", "portfolio.prices.update(clean)",
     "portfolio.prices.clear()"),
    (20, "update_prices", "SVR", "return OK, len(clean)",
     "return OK, len(prices)"),
    (21, "update_prices", "CRP", "return OK, len(clean)",
     "return OK, len(clean) + 1"),
    (22, "update_prices", "SVR", "return code, 0", "return OK, 0"),
    (23, "update_prices", "SVR", 'return "NO_PORTFOLIO", 0',
     'return "NO_PORTFOLIO", 1'),
    (24, "update_prices", "SVR", "continue", "break"),
    (25, "parse_prices_csv", "UOI", "not isinstance(text, str)",
     "isinstance(text, str)"),
    (26, "parse_prices_csv", "MCD", 'text.lstrip("\\ufeff")', "text"),
    (27, "parse_prices_csv", "COR", "if not any(cell.strip() for cell in row)",
     "if all(cell.strip() for cell in row)"),
    (28, "parse_prices_csv", "MCD", "any(cell.strip() for cell in row)",
     "any(cell for cell in row)"),
    (29, "parse_prices_csv", "UOI", "if not header_seen:\n                if",
     "if header_seen:\n                if"),
    (30, "parse_prices_csv", "MCD", "[cell.strip().lower() for cell in row]",
     "[cell.lower() for cell in row]"),
    (31, "parse_prices_csv", "MCD", "[cell.strip().lower() for cell in row]",
     "[cell.strip() for cell in row]"),
    (32, "parse_prices_csv", "ROR", "!= [\n", "== [\n"),
    (33, "parse_prices_csv", "CRP", '"symbol", "price"]',
     '"symbol", "cost"]'),
    (34, "parse_prices_csv", "SVR", "header_seen = True",
     "header_seen = False"),
    (35, "parse_prices_csv", "ROR", "len(row) != 2", "len(row) == 2"),
    (36, "parse_prices_csv", "CRP", "len(row) != 2", "len(row) != 3"),
    (37, "parse_prices_csv", "AOR", '"CSV_ROW_INVALID:" + str(line)',
     '"CSV_ROW_INVALID:" + str(line + 1)'),
    (38, "parse_prices_csv", "MCD", "row[0].strip().upper()",
     "row[0].upper()"),
    (39, "parse_prices_csv", "MCD", "row[0].strip().upper()",
     "row[0].strip()"),
    (40, "parse_prices_csv", "ROR", "SYMBOL_PATTERN.fullmatch(symbol) is None",
     "SYMBOL_PATTERN.fullmatch(symbol) is not None"),
    (41, "parse_prices_csv", "AOR", '"SYMBOL_INVALID:" + str(line)',
     '"SYMBOL_INVALID:" + str(line - 1)'),
    (42, "parse_prices_csv", "UOI", "if symbol in prices",
     "if symbol not in prices"),
    (43, "parse_prices_csv", "AOR", '"DUPLICATE_SYMBOL:" + str(line)',
     '"DUPLICATE_SYMBOL:" + str(line + 1)'),
    (44, "parse_prices_csv", "MCD", "text_price = row[1].strip()",
     "text_price = row[1]"),
    (45, "parse_prices_csv", "ROR",
     "PRICE_PATTERN.fullmatch(text_price) is None",
     "PRICE_PATTERN.fullmatch(text_price) is not None"),
    (46, "parse_prices_csv", "SVR", "PRICE_PATTERN.fullmatch(text_price)",
     "PRICE_PATTERN.match(text_price)"),
    (47, "parse_prices_csv", "AOR",
     '"PRICE_INVALID:" + str(line), {}\n            price',
     '"PRICE_INVALID:" + str(line + 1), {}\n            price'),
    (48, "parse_prices_csv", "UOI", "if not is_positive_number(price)",
     "if is_positive_number(price)"),
    (49, "parse_prices_csv", "AOR",
     '"PRICE_INVALID:" + str(line), {}\n            if len',
     '"PRICE_INVALID:" + str(line - 1), {}\n            if len'),
    (50, "parse_prices_csv", "ROR", "len(prices) >= MAX_PRICE_ROWS",
     "len(prices) > MAX_PRICE_ROWS"),
    (51, "parse_prices_csv", "ROR", "len(prices) >= MAX_PRICE_ROWS",
     "len(prices) == 0"),
    (52, "parse_prices_csv", "SVR", "prices[symbol] = price",
     "prices[symbol] = 1.0"),
    (53, "parse_prices_csv", "SVR", "prices[symbol] = price",
     "prices[text_price] = price"),
    (54, "parse_prices_csv", "UOI", "if not header_seen:\n        return",
     "if header_seen:\n        return"),
    (55, "parse_prices_csv", "UOI", "if not prices:", "if prices:"),
    (56, "parse_prices_csv", "SVR", "return OK, prices", "return OK, {}"),
    (57, "parse_prices_csv", "SVR", 'return "CSV_INVALID", {}',
     'return "CSV_EMPTY", {}'),
    (58, "parse_prices_csv", "SVR", "line = reader.line_num",
     "line = 1"),
    (59, "load_prices_csv", "ROR", "portfolio is None",
     "portfolio is not None"),
    (60, "load_prices_csv", "UOI", "not isinstance(path, str)",
     "isinstance(path, str)"),
    (61, "load_prices_csv", "COR", "or path.strip()", "and path.strip()"),
    (62, "load_prices_csv", "MCD", "path.strip()", "path"),
    (63, "load_prices_csv", "ROR", 'path.strip() == ""',
     'path.strip() != ""'),
    (64, "load_prices_csv", "UOI", 'not path.lower().endswith(".csv")',
     'path.lower().endswith(".csv")'),
    (65, "load_prices_csv", "MCD", "path.lower().endswith", "path.endswith"),
    (66, "load_prices_csv", "CRP", 'endswith(".csv")', 'endswith(".txt")'),
    (67, "load_prices_csv", "UOI", "not os.path.exists(path)",
     "os.path.exists(path)"),
    (68, "load_prices_csv", "UOI", "if os.path.isdir(path)",
     "if not os.path.isdir(path)"),
    (69, "load_prices_csv", "ROR", "size == 0", "size != 0"),
    (70, "load_prices_csv", "ROR", "size == 0", "size <= 0"),
    (71, "load_prices_csv", "ROR", "size > MAX_FILE_BYTES",
     "size >= MAX_FILE_BYTES"),
    (72, "load_prices_csv", "ROR", "size > MAX_FILE_BYTES",
     "size < MAX_FILE_BYTES"),
    (73, "load_prices_csv", "CRP", '"utf-8-sig"', '"utf-8"'),
    (74, "load_prices_csv", "CRP", 'newline=""', "newline=None"),
    (75, "load_prices_csv", "SVR", 'return "NOT_TEXT", 0',
     'return "READ_FAILED", 0'),
    (76, "load_prices_csv", "SVR", 'return "READ_FAILED", 0',
     'return "NOT_TEXT", 0'),
    (77, "load_prices_csv", "ROR", "if code != OK:", "if code == OK:"),
    (78, "load_prices_csv", "SVR", "return code, 0", "return OK, 0"),
    (79, "load_prices_csv", "CRP", "update_prices(portfolio, prices, True)",
     "update_prices(portfolio, prices, False)"),
    (80, "load_prices_csv", "SVR", "update_prices(portfolio, prices, True)",
     "update_prices(portfolio, {}, True)"),
]

# Numbers of mutants that no input can tell apart from the original.
# 70: a file size is never below 0, so size <= 0 and size == 0 agree.
# 73: the loader reads with utf-8-sig, which drops a byte order mark, and
#     the parser drops one too (lstrip), so utf-8 gives the same prices.
EQUIVALENT = [70, 73]


def make_portfolio(setup):
    """Return a portfolio that holds A, B and cash, or None."""
    if setup == "none":
        return None
    portfolio = Portfolio("Main", "GIA", "GBP")
    portfolio.holdings["A"] = Holding("A", "stock", 2, 5.0)
    portfolio.holdings["B"] = Holding("B", "etf", 3, 4.0)
    portfolio.holdings["CASH"] = Holding("CASH", "cash", 9, 1.0)
    return portfolio


def rows(count):
    """Return CSV text with `count` rows."""
    return "symbol,price\n" + "".join(
        "S%d,1\n" % index for index in range(count))


UPDATE_INPUTS = [
    ("none", {"A": 1}, False), ("none", {}, False),
    ("held", {}, False), ("held", [("A", 1)], False), ("held", None, False),
    ("held", {"A": 5}, False), ("held", {"A": 5}, True),
    ("held", {"A": 5, "B": 6}, False), ("held", {" a ": 5.5}, False),
    ("held", {"a": 5, "B": 6}, True),
    ("held", {"Z": 1}, False), ("held", {"Z": 1}, True),
    ("held", {"Z": 1, "A": 2}, True), ("held", {"A": 2, "Z": 1}, True),
    ("held", {"Z": 1, "Y": 2}, True),
    ("held", {5: 1}, False), ("held", {5: 1}, True), ("held", {None: 1}, True),
    ("held", {"CASH": 1}, False), ("held", {"cash": 1}, True),
    ("held", {"A": 0}, False), ("held", {"A": -1}, False),
    ("held", {"A": 0.01}, False), ("held", {"A": 1}, False),
    ("held", {"A": 0.5}, False), ("held", {"A": 1e-9}, False),
    ("held", {"A": "5"}, False), ("held", {"A": None}, False),
    ("held", {"A": True}, False), ("held", {"A": float("nan")}, False),
    ("held", {"A": float("inf")}, False), ("held", {"A": 10 ** 400}, False),
    ("held", {"A": 5, " a": 6}, False), ("held", {"A": 5, "a": 5}, False),
    ("held", {"A": 5, "B": 0}, False), ("held", {"A": 0, "B": 5}, False),
    ("held", {"A": 5, "B": 6, "CASH": 1}, False),
]
PARSE_INPUTS = [
    None, 5, b"symbol,price\nA,1", "", "\n", " \n \n", ",\n", "\ufeff",
    "symbol,price", "symbol,price\n", "\ufeffsymbol,price\nA,1",
    "  Symbol , PRICE \nA,1", "SYMBOL,PRICE\nA,1", "symbol,cost\nA,1",
    "a,b\nA,1", "symbol\nA,1", "symbol,price,x\nA,1", "symbol price\nA,1",
    "\n\nsymbol,price\n\nA,1\n\n", "symbol,price\nA,1\n \nB,2",
    "symbol,price\nA,1\n,\nB,2", "symbol,price\n ,1\nB,2",
    "symbol,price\n,\n", "symbol,price\nA,1", "symbol,price\r\nA,1\r\n",
    "symbol,price\nA", "symbol,price\nA,1,2", "symbol,price\nA,1\nB",
    "symbol,price\nA B,1", "symbol,price\n!,1", "symbol,price\na,1",
    " a ,1".join(["symbol,price\n", ""]), "symbol,price\n\"a\",1",
    "symbol,price\nA,1\nA,2", "symbol,price\nA,1\na,2",
    "symbol,price\nA,1\n\nA,2", "symbol,price\nA,1\nB,2\nB,3",
    "symbol,price\nA,x", "symbol,price\nA,.5", "symbol,price\nA,5.",
    "symbol,price\nA,-5", "symbol,price\nA,+5", "symbol,price\nA,1e3",
    "symbol,price\nA,1,5", "symbol,price\nA, 5 ", "symbol,price\nA, 5.25",
    "symbol,price\nA,0", "symbol,price\nA,0.0", "symbol,price\nA,0.001",
    "symbol,price\nA," + "9" * 400, "symbol,price\n\nA,x",
    "symbol,price\nA,1\nB,x", "symbol,price\nA,1\nB x,1",
    "symbol,price\n\nA B,1", "symbol,price\nA,1\n\nB,x",
    "symbol,price\nA,1\nA,x",
    rows(999), rows(1000), rows(1001), rows(1002),
    rows(1000) + "S0,1\n", rows(1000) + "S1000,x\n",
    "symbol,price\nA," + "1" * 200000,
    "symbol,price\n\"A\n,1\n", "symbol,price\n\"A\",\"1",
]
LOAD_FILES = [
    # Name, bytes. The names are created in a new folder for each call.
    ("p.csv", b"symbol,price\nA,1\n"), ("P.CSV", b"symbol,price\nA,1\n"),
    ("p.csv", b"\xef\xbb\xbfsymbol,price\nA,1\n"),
    ("p.csv", b"symbol,price\r\nA,1\r\nZ,2\r\n"),
    ("p.csv", b"symbol,price\rA,1\r"),
    ("p.csv", b"symbol,price\nZ,1\n"), ("p.csv", b"symbol,price\n"),
    ("p.csv", b"a,b\n"), ("p.csv", b"symbol,price\nA,x\n"),
    ("p.csv", b"symbol,price\nA,\"1\n2\"\n"),
    ("p.csv", b"symbol,price\nA,1\nB,2\nCASH,1\n"),
    ("p.csv", b""), ("p.csv", b" "), ("p.csv", b"\xff\xfe"),
    ("p.csv", b"\xe9"), ("p.csv", b"symbol,price\nA,1\n" + b" " * 999000),
    ("p.csv", b" " * 1000000), ("p.csv", b" " * 1000001),
    ("p.csv", b"symbol,price\nA,1\n" + b" " * 1000000),
    ("p.txt", b"symbol,price\nA,1\n"), ("p", b"symbol,price\nA,1\n"),
    ("p.csv.txt", b"symbol,price\nA,1\n"),
]
LOAD_SPECIAL = [
    "none", "blank", "empty_text", "not_text", "missing", "dir",
    "read_fails", "read_fails_value", "txt_upper",
]


def update_summary(function, setup, prices, skip):
    """Return the result and the prices set, or the error's name."""
    portfolio = make_portfolio(setup)
    try:
        result = function(portfolio, prices, skip)
    except (TypeError, AttributeError, ValueError, OverflowError,
            KeyError) as error:
        return type(error).__name__
    after = None if portfolio is None else dict(portfolio.prices)
    return result, after


def parse_summary(function, text):
    """Return the result of the parser, or the error's name."""
    try:
        return function(text)
    except (TypeError, AttributeError, ValueError, OverflowError) as error:
        return type(error).__name__


def load_summary(function, case):
    """Return the result of the loader and the prices set."""
    folder = tempfile.mkdtemp()
    try:
        portfolio = make_portfolio("none" if case == "none" else "held")
        patch = None
        if isinstance(case, tuple):
            name, data = case
            path = os.path.join(folder, name)
            with open(path, "wb") as handle:
                handle.write(data)
        else:
            path = os.path.join(folder, "p.csv")
            with open(path, "w") as handle:
                handle.write("symbol,price\nA,1\n")
            if case == "blank":
                path = "  "
            elif case == "empty_text":
                path = ""
            elif case == "not_text":
                path = 5
            elif case == "missing":
                path = os.path.join(folder, "gone.csv")
            elif case == "dir":
                path = os.path.join(folder, "d.csv")
                os.mkdir(path)
            elif case == "read_fails":
                patch = mock.patch("builtins.open", side_effect=OSError)
            elif case == "read_fails_value":
                patch = mock.patch("builtins.open", side_effect=ValueError)
            elif case == "txt_upper":
                path = os.path.join(folder, "p.CSV")
                with open(path, "w") as handle:
                    handle.write("symbol,price\nA,1\n")
        try:
            if patch is None:
                result = function(portfolio, path)
            else:
                with patch:
                    result = function(portfolio, path)
        except (TypeError, AttributeError, ValueError, OverflowError,
                OSError) as error:
            return type(error).__name__
        after = None if portfolio is None else dict(portfolio.prices)
        return result, after
    finally:
        shutil.rmtree(folder, True)


def make_mutant(name, original, mutated):
    """Return the function with one piece of code replaced."""
    source = inspect.getsource(getattr(portfolio_module, name))
    if source.count(original) != 1:
        raise AssertionError("Expected one match for: " + original)
    namespace = dict(vars(portfolio_module))
    exec(source.replace(original, mutated), namespace)
    return namespace[name]


def is_killed(name, mutant):
    """Return True if any input separates the mutant from the original."""
    original = getattr(portfolio_module, name)
    if name == "update_prices":
        return any(
            update_summary(mutant, *case) != update_summary(original, *case)
            for case in UPDATE_INPUTS)
    if name == "parse_prices_csv":
        return any(
            parse_summary(mutant, text) != parse_summary(original, text)
            for text in PARSE_INPUTS)
    # The loader calls update_prices and parse_prices_csv by name from the
    # module namespace, so the mutant uses the real helpers.
    return any(
        load_summary(mutant, case) != load_summary(original, case)
        for case in LOAD_FILES + LOAD_SPECIAL)


class TestMutation(unittest.TestCase):
    """Runs every mutant against the test inputs."""

    def test_original_functions_give_the_expected_results(self):
        """Sanity check of some inputs on the original functions."""
        original = portfolio_module
        self.assertEqual(
            (("OK", 2), {"A": 5, "B": 6}),
            update_summary(original.update_prices, "held",
                           {"a": 5, " B": 6}, False))
        self.assertEqual(
            ("OK", {"A": 1.0}),
            parse_summary(original.parse_prices_csv, "symbol,price\nA,1"))
        self.assertEqual(
            (("OK", 1), {"A": 1.0}),
            load_summary(original.load_prices_csv,
                         ("p.csv", b"symbol,price\nA,1\nZ,2\n")))

    def test_every_mutant_is_killed(self):
        """Mutation score is 100%: all non-equivalent mutants are killed."""
        survivors = []
        for number, name, operator, original, mutated in MUTANTS:
            if number in EQUIVALENT:
                continue
            with self.subTest(mutant=number, operator=operator):
                if not is_killed(name, make_mutant(name, original, mutated)):
                    survivors.append(number)
        self.assertEqual([], survivors)

    def test_equivalent_mutants_really_are_equivalent(self):
        """No input separates an equivalent mutant from the original."""
        for number, name, _, original, mutated in MUTANTS:
            if number in EQUIVALENT:
                with self.subTest(mutant=number):
                    self.assertFalse(
                        is_killed(name, make_mutant(name, original, mutated)))

    def test_score(self):
        """Killed / (total - equivalent) must be 1."""
        killed = sum(
            1 for number, name, _, original, mutated in MUTANTS
            if number not in EQUIVALENT
            and is_killed(name, make_mutant(name, original, mutated)))
        self.assertEqual(len(MUTANTS) - len(EQUIVALENT), killed)


if __name__ == "__main__":
    unittest.main()
