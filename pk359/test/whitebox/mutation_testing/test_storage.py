"""White-box tests: mutation testing.

Tool: unittest. Each mutant is a copy of one story #12 function with one
small fault, made with these operators: ROR relational operator
replacement, COR conditional operator replacement, AOR arithmetic operator
replacement, UOI unary operator insertion or removal, SVR scalar variable
replacement, CRP constant replacement, MCD method call deletion, MCI
method call insertion, MCR method call replacement and LOP loop change.
A mutant is killed when at least one test input gives a different result
from the original function. For functions that write or read files the
result also includes the text of the file and any file left behind.

Functions mutated: portfolio_to_dict, holding_from_dict,
portfolio_from_dict, parse_portfolio_json, save_portfolios and
load_portfolios. A mutant replaces only its own function. The functions it
calls stay original, so every mutant is judged on its own function.

Mutation score = killed / (total - equivalent). The score is checked by
test_every_mutant_is_killed, and the equivalent mutants (which no input
can tell apart from the original) are listed in EQUIVALENT with the reason.
"""

import contextlib
import inspect
import json
import os
import tempfile
import unittest
from unittest import mock

from investment_assistant import portfolio as portfolio_module
from investment_assistant.portfolio import Holding, Portfolio

# Function, number, operator, original code, mutated code.
MUTANTS = [
    # portfolio_to_dict
    ("portfolio_to_dict", 1, "SVR", '"name": portfolio.name,',
     '"name": portfolio.account_type,'),
    ("portfolio_to_dict", 2, "SVR",
     '"account_type": portfolio.account_type,',
     '"account_type": portfolio.base_currency,'),
    ("portfolio_to_dict", 3, "SVR",
     '"base_currency": portfolio.base_currency,',
     '"base_currency": portfolio.name,'),
    ("portfolio_to_dict", 4, "SVR", '"symbol": h.symbol,',
     '"symbol": h.asset_type,'),
    ("portfolio_to_dict", 5, "SVR", '"asset_type": h.asset_type,',
     '"asset_type": h.symbol,'),
    ("portfolio_to_dict", 6, "SVR", '"quantity": h.quantity,',
     '"quantity": h.average_cost,'),
    ("portfolio_to_dict", 7, "SVR", '"average_cost": h.average_cost,',
     '"average_cost": h.quantity,'),
    ("portfolio_to_dict", 8, "LOP", "for h in portfolio.holdings.values()",
     "for h in list(portfolio.holdings.values())[1:]"),
    ("portfolio_to_dict", 9, "LOP", "for h in portfolio.holdings.values()",
     "for h in reversed(list(portfolio.holdings.values()))"),
    # holding_from_dict
    ("holding_from_dict", 1, "UOI", "if not isinstance(raw, dict):",
     "if isinstance(raw, dict):"),
    ("holding_from_dict", 2, "UOI", "if not isinstance(symbol, str) or",
     "if isinstance(symbol, str) or"),
    ("holding_from_dict", 3, "COR",
     "not isinstance(symbol, str) or SYMBOL",
     "not isinstance(symbol, str) and SYMBOL"),
    ("holding_from_dict", 4, "ROR", "fullmatch(symbol) is None",
     "fullmatch(symbol) is not None"),
    ("holding_from_dict", 5, "MCR", "SYMBOL_PATTERN.fullmatch(symbol)",
     "SYMBOL_PATTERN.match(symbol)"),
    ("holding_from_dict", 6, "UOI",
     'raw.get("asset_type") not in ASSET_TYPES',
     'raw.get("asset_type") in ASSET_TYPES'),
    ("holding_from_dict", 7, "SVR",
     'if raw.get("asset_type") not in',
     'if raw.get("symbol") not in'),
    ("holding_from_dict", 8, "UOI",
     'if not is_positive_number(raw.get("quantity")):',
     'if is_positive_number(raw.get("quantity")):'),
    ("holding_from_dict", 9, "SVR",
     'if not is_positive_number(raw.get("quantity")):',
     'if not is_positive_number(raw.get("average_cost")):\n'
     '        return "QUANTITY_INVALID", None\n'
     '    if not is_positive_number(raw.get("quantity")):'),
    ("holding_from_dict", 10, "UOI",
     'if not is_positive_number(raw.get("average_cost")):\n'
     '        return "COST_INVALID"',
     'if is_positive_number(raw.get("average_cost")):\n'
     '        return "COST_INVALID"'),
    ("holding_from_dict", 11, "SVR",
     'if not is_positive_number(raw.get("average_cost")):\n'
     '        return "COST_INVALID"',
     'if not is_positive_number(raw.get("quantity")):\n'
     '        return "COST_INVALID"'),
    ("holding_from_dict", 12, "SVR",
     'raw["quantity"], raw["average_cost"]',
     'raw["average_cost"], raw["quantity"]'),
    ("holding_from_dict", 13, "CRP", 'return "COST_INVALID", None',
     'return "QUANTITY_INVALID", None'),
    # portfolio_from_dict
    ("portfolio_from_dict", 1, "UOI", "if not isinstance(entry, dict):",
     "if isinstance(entry, dict):"),
    ("portfolio_from_dict", 2, "UOI", "not isinstance(name, str)\n",
     "isinstance(name, str)\n"),
    ("portfolio_from_dict", 3, "COR",
     'not isinstance(name, str)\n        or name.strip() == ""',
     'not isinstance(name, str)\n        and name.strip() == ""'),
    ("portfolio_from_dict", 4, "ROR", 'name.strip() == ""',
     'name.strip() != ""'),
    ("portfolio_from_dict", 5, "COR",
     'name.strip() == ""\n        or len(name)',
     'name.strip() == ""\n        and len(name)'),
    ("portfolio_from_dict", 6, "ROR", "len(name) > MAX_NAME_LENGTH",
     "len(name) >= MAX_NAME_LENGTH"),
    ("portfolio_from_dict", 7, "ROR", "len(name) > MAX_NAME_LENGTH",
     "len(name) < MAX_NAME_LENGTH"),
    ("portfolio_from_dict", 8, "MCI", "len(name) > MAX_NAME_LENGTH",
     "len(name.strip()) > MAX_NAME_LENGTH"),
    ("portfolio_from_dict", 9, "UOI",
     'entry.get("account_type") not in ACCOUNT_TYPES',
     'entry.get("account_type") in ACCOUNT_TYPES'),
    ("portfolio_from_dict", 10, "SVR",
     'entry.get("account_type") not in ACCOUNT_TYPES',
     'entry.get("base_currency") not in ACCOUNT_TYPES'),
    ("portfolio_from_dict", 11, "UOI",
     'entry.get("base_currency") not in SUPPORTED_CURRENCIES',
     'entry.get("base_currency") in SUPPORTED_CURRENCIES'),
    ("portfolio_from_dict", 12, "SVR",
     'entry.get("base_currency") not in SUPPORTED_CURRENCIES',
     'entry.get("base_currency") not in ACCOUNT_TYPES'),
    ("portfolio_from_dict", 13, "UOI",
     "if not isinstance(holdings, list):",
     "if isinstance(holdings, list):"),
    ("portfolio_from_dict", 14, "ROR", "len(holdings) > MAX_HOLDINGS",
     "len(holdings) >= MAX_HOLDINGS"),
    ("portfolio_from_dict", 15, "ROR", "len(holdings) > MAX_HOLDINGS",
     "len(holdings) < MAX_HOLDINGS"),
    ("portfolio_from_dict", 16, "MCD", "name.strip(), entry",
     "name, entry"),
    ("portfolio_from_dict", 17, "SVR",
     'entry["account_type"], entry["base_currency"]',
     'entry["base_currency"], entry["account_type"]'),
    ("portfolio_from_dict", 18, "ROR", "if code != OK:", "if code == OK:"),
    ("portfolio_from_dict", 19, "SVR", "return code, None",
     'return "HOLDING_INVALID", None'),
    ("portfolio_from_dict", 20, "UOI",
     "if holding.symbol in portfolio.holdings:",
     "if holding.symbol not in portfolio.holdings:"),
    ("portfolio_from_dict", 21, "SVR",
     "portfolio.holdings[holding.symbol] = holding",
     'portfolio.holdings[raw["symbol"]] = holding'),
    ("portfolio_from_dict", 22, "SVR", "return OK, portfolio",
     "return OK, None"),
    ("portfolio_from_dict", 23, "LOP", "for raw in holdings:",
     "for raw in holdings[:1]:"),
    ("portfolio_from_dict", 24, "LOP", "for raw in holdings:",
     "for raw in holdings[1:]:"),
    # parse_portfolio_json
    ("parse_portfolio_json", 1, "ROR", 'text.strip() == ""',
     'text.strip() != ""'),
    ("parse_portfolio_json", 2, "MCD", 'text.strip() == ""',
     'text == ""'),
    ("parse_portfolio_json", 3, "SVR", "except (ValueError, RecursionError):",
     "except ValueError:"),
    ("parse_portfolio_json", 4, "SVR", "except (ValueError, RecursionError):",
     "except RecursionError:"),
    ("parse_portfolio_json", 5, "UOI", "if not isinstance(data, dict):",
     "if isinstance(data, dict):"),
    ("parse_portfolio_json", 6, "UOI",
     "if not isinstance(version, int) or",
     "if isinstance(version, int) or"),
    ("parse_portfolio_json", 7, "COR",
     "isinstance(version, int) or isinstance(version, bool)",
     "isinstance(version, int) and isinstance(version, bool)"),
    ("parse_portfolio_json", 8, "UOI",
     "or isinstance(version, bool)",
     "or not isinstance(version, bool)"),
    ("parse_portfolio_json", 9, "ROR", "version > SCHEMA_VERSION",
     "version >= SCHEMA_VERSION"),
    ("parse_portfolio_json", 10, "ROR", "version > SCHEMA_VERSION",
     "version < SCHEMA_VERSION"),
    ("parse_portfolio_json", 11, "ROR", "version < 1", "version <= 1"),
    ("parse_portfolio_json", 12, "CRP", "version < 1", "version < 2"),
    ("parse_portfolio_json", 13, "UOI", "if not isinstance(entries, list):",
     "if isinstance(entries, list):"),
    ("parse_portfolio_json", 14, "ROR", "len(entries) > MAX_PORTFOLIOS",
     "len(entries) >= MAX_PORTFOLIOS"),
    ("parse_portfolio_json", 15, "ROR", "len(entries) > MAX_PORTFOLIOS",
     "len(entries) < MAX_PORTFOLIOS"),
    ("parse_portfolio_json", 16, "ROR", "if code != OK:", "if code == OK:"),
    ("parse_portfolio_json", 17, "AOR", 'code + ":" + str(index)',
     'code + ":" + str(index + 1)'),
    ("parse_portfolio_json", 18, "SVR", 'code + ":" + str(index)', "code"),
    ("parse_portfolio_json", 19, "AOR", '"DUPLICATE_NAME:" + str(index)',
     '"DUPLICATE_NAME:" + str(index + 1)'),
    ("parse_portfolio_json", 20, "UOI",
     "if portfolio.name.lower() in names:",
     "if portfolio.name.lower() not in names:"),
    ("parse_portfolio_json", 21, "MCD", "if portfolio.name.lower() in names",
     "if portfolio.name in names"),
    ("parse_portfolio_json", 22, "MCD", "names.add(portfolio.name.lower())",
     "names.add(portfolio.name)"),
    ("parse_portfolio_json", 23, "SVR",
     "portfolios[portfolio.name] = portfolio",
     "portfolios[str(index)] = portfolio"),
    ("parse_portfolio_json", 24, "LOP", "enumerate(entries)",
     "enumerate(entries, 1)"),
    ("parse_portfolio_json", 25, "LOP", "enumerate(entries)",
     "enumerate(entries[:1])"),
    ("parse_portfolio_json", 26, "SVR", "return OK, portfolios",
     "return OK, {}"),
    ("parse_portfolio_json", 27, "SVR", 'data.get("version")',
     'data.get("portfolios")'),
    ("parse_portfolio_json", 28, "SVR", 'data.get("portfolios")',
     'data.get("version")'),
    # save_portfolios
    ("save_portfolios", 1, "UOI", "if not isinstance(path, str) or",
     "if isinstance(path, str) or"),
    ("save_portfolios", 2, "COR", 'or path.strip() == ""',
     'and path.strip() == ""'),
    ("save_portfolios", 3, "ROR", 'path.strip() == ""',
     'path.strip() != ""'),
    ("save_portfolios", 4, "UOI", "if not isinstance(portfolios, dict):",
     "if isinstance(portfolios, dict):"),
    ("save_portfolios", 5, "ROR", "len(portfolios) > MAX_PORTFOLIOS",
     "len(portfolios) >= MAX_PORTFOLIOS"),
    ("save_portfolios", 6, "ROR", "len(portfolios) > MAX_PORTFOLIOS",
     "len(portfolios) < MAX_PORTFOLIOS"),
    ("save_portfolios", 7, "UOI", "if not isinstance(portfolio, Portfolio):",
     "if isinstance(portfolio, Portfolio):"),
    ("save_portfolios", 8, "ROR", "if name != portfolio.name:",
     "if name == portfolio.name:"),
    ("save_portfolios", 9, "UOI", "if os.path.isdir(path):",
     "if not os.path.isdir(path):"),
    ("save_portfolios", 10, "ROR", 'folder != "" and', 'folder == "" and'),
    ("save_portfolios", 11, "COR", 'folder != "" and not',
     'folder != "" or not'),
    ("save_portfolios", 12, "UOI", "and not os.path.isdir(folder)",
     "and os.path.isdir(folder)"),
    ("save_portfolios", 13, "COR",
     "os.path.exists(path) and not os.access",
     "os.path.exists(path) or not os.access"),
    ("save_portfolios", 14, "UOI", "and not os.access(path, os.W_OK)",
     "and os.access(path, os.W_OK)"),
    ("save_portfolios", 15, "UOI", "if os.path.exists(path) and",
     "if not os.path.exists(path) and"),
    ("save_portfolios", 16, "AOR", '"version": SCHEMA_VERSION,',
     '"version": SCHEMA_VERSION + 1,'),
    ("save_portfolios", 17, "LOP", "for p in portfolios.values()",
     "for p in reversed(list(portfolios.values()))"),
    ("save_portfolios", 18, "SVR", 'temp_path = path + ".tmp"',
     "temp_path = path"),
    ("save_portfolios", 19, "SVR", "os.replace(temp_path, path)",
     "os.replace(temp_path, temp_path)"),
    ("save_portfolios", 20, "CRP", "indent=2", "indent=4"),
    ("save_portfolios", 21, "SVR", 'encoding="utf-8"', 'encoding="ascii"'),
    ("save_portfolios", 22, "SVR", "except (OSError, ValueError):",
     "except OSError:"),
    ("save_portfolios", 23, "SVR", "    return OK\n",
     '    return "WRITE_FAILED"\n'),
    ("save_portfolios", 24, "LOP",
     "for name, portfolio in portfolios.items():",
     "for name, portfolio in list(portfolios.items())[:1]:"),
    ("save_portfolios", 25, "SVR", "os.access(path, os.W_OK)",
     "os.access(path, os.R_OK)"),
    # load_portfolios
    ("load_portfolios", 1, "UOI", "if not isinstance(path, str) or",
     "if isinstance(path, str) or"),
    ("load_portfolios", 2, "COR", 'or path.strip() == ""',
     'and path.strip() == ""'),
    ("load_portfolios", 3, "ROR", 'path.strip() == ""',
     'path.strip() != ""'),
    ("load_portfolios", 4, "UOI", 'if not path.lower().endswith(".json"):',
     'if path.lower().endswith(".json"):'),
    ("load_portfolios", 5, "MCD", "path.lower().endswith",
     "path.endswith"),
    ("load_portfolios", 6, "CRP", 'endswith(".json")',
     'endswith("json")'),
    ("load_portfolios", 7, "UOI", "if not os.path.exists(path):",
     "if os.path.exists(path):"),
    ("load_portfolios", 8, "UOI", "if os.path.isdir(path):",
     "if not os.path.isdir(path):"),
    ("load_portfolios", 9, "ROR", "if size == 0:", "if size != 0:"),
    ("load_portfolios", 10, "ROR", "if size == 0:", "if size <= 0:"),
    ("load_portfolios", 11, "ROR", "if size > MAX_FILE_BYTES:",
     "if size >= MAX_FILE_BYTES:"),
    ("load_portfolios", 12, "ROR", "if size > MAX_FILE_BYTES:",
     "if size < MAX_FILE_BYTES:"),
    ("load_portfolios", 13, "CRP", 'encoding="utf-8-sig"',
     'encoding="utf-8"'),
    ("load_portfolios", 14, "CRP", 'encoding="utf-8-sig"',
     'encoding="latin-1"'),
    ("load_portfolios", 15, "SVR", "except UnicodeDecodeError:",
     "except ValueError:"),
    ("load_portfolios", 16, "CRP", 'return "NOT_TEXT", {}',
     'return "READ_FAILED", {}'),
    ("load_portfolios", 17, "SVR", "except OSError:", "except IOError:"),
    ("load_portfolios", 18, "MCI", "parse_portfolio_json(text)",
     "parse_portfolio_json(text.strip())"),
    ("load_portfolios", 19, "AOR", "size = os.path.getsize(path)",
     "size = os.path.getsize(path) - 1"),
    ("load_portfolios", 20, "SVR", "return parse_portfolio_json(text)",
     'return "OK", {}'),
]

# (function, number) of mutants that no input can tell apart from the
# original function, and why.
EQUIVALENT = {
    # raw["symbol"] and holding.symbol are the same text.
    ("portfolio_from_dict", 21),
    # json.dump writes only ASCII, so the file encoding makes no change.
    ("save_portfolios", 21),
    # A file size is never below 0, so "<= 0" and "== 0" agree.
    ("load_portfolios", 10),
    # UnicodeDecodeError is the only ValueError that reading text raises.
    ("load_portfolios", 15),
    # IOError is another name for OSError.
    ("load_portfolios", 17),
    # JSON ignores spaces round the text, and BOMs are not spaces.
    ("load_portfolios", 18),
}


def stored_holding(i=0, **changes):
    """Return a valid stored holding whose symbol is S<i>."""
    raw = {"symbol": "S" + str(i), "asset_type": "etf", "quantity": 2,
           "average_cost": 3.5}
    raw.update(changes)
    return raw


def stored_entry(name="Main", count=1, **changes):
    """Return a valid stored portfolio with count holdings."""
    raw = {"name": name, "account_type": "ISA", "base_currency": "GBP",
           "holdings": [stored_holding(i) for i in range(count)]}
    raw.update(changes)
    return raw


def stored_text(entries=None, **changes):
    """Return the text of a saved file."""
    data = {"version": 1,
            "portfolios": [stored_entry()] if entries is None else entries}
    data.update(changes)
    return json.dumps(data)


def make_portfolio(name="Main", account="ISA", currency="GBP", count=2):
    """Return a portfolio whose holdings have different values."""
    portfolio = Portfolio(name, account, currency)
    kinds = ["stock", "bond", "cash"]
    for i in range(count):
        symbol = "S" + str(i)
        portfolio.holdings[symbol] = Holding(
            symbol, kinds[i % 3], 1 + i, 2.5 + i)
    return portfolio


def holdings_50(**changes):
    """Return 50 stored holdings, with changes to the last one."""
    holdings = [stored_holding(i) for i in range(50)]
    holdings[49].update(changes)
    return holdings


# Arguments for the functions that need no files.
PURE_INPUTS = {
    "portfolio_to_dict": [
        (make_portfolio("Main", "ISA", "USD", 3),),
        (make_portfolio("Kids", "JISA", "EUR", 0),),
        (make_portfolio("Solo", "SIPP", "GBP", 1),),
    ],
    "holding_from_dict": [
        (stored_holding(),), (5,), ([],),
        (stored_holding(symbol=7),), (stored_holding(symbol="x y"),),
        (stored_holding(symbol="vusa"),),
        (stored_holding(symbol="VUSA x"),),
        (stored_holding(symbol="A"),),
        (stored_holding(asset_type="gold"),),
        (stored_holding(asset_type="bond"),),
        (stored_holding(quantity=0),), (stored_holding(quantity="2"),),
        (stored_holding(quantity=True),),
        (stored_holding(average_cost=0),),
        (stored_holding(average_cost=-1),),
        (stored_holding(quantity=0, average_cost=3.5),),
        (stored_holding(quantity=2, average_cost=0),),
        ({"asset_type": "etf", "quantity": 2, "average_cost": 3.5},),
    ],
    "portfolio_from_dict": [
        (stored_entry(),), (5,), (None,),
        (stored_entry(name="  Main "),), (stored_entry(name="x" * 30),),
        (stored_entry(name="x" * 31),),
        (stored_entry(name=" " + "x" * 30),),
        (stored_entry(name=5),), (stored_entry(name=""),),
        (stored_entry(name="   "),), (stored_entry(name=None),),
        (stored_entry(account_type="PENSION"),),
        (stored_entry(account_type="GIA", base_currency="USD"),),
        (stored_entry(account_type="SIPP", base_currency="EUR"),),
        (stored_entry(base_currency="JPY"),),
        (stored_entry(holdings=None),), (stored_entry(holdings=()),),
        (stored_entry(holdings=[]),),
        (stored_entry(holdings=holdings_50()),),
        (stored_entry(holdings=holdings_50() + [stored_holding(50)]),),
        (stored_entry(holdings=[stored_holding(0), stored_holding(1)]),),
        (stored_entry(holdings=[stored_holding(0, quantity=0)]),),
        (stored_entry(
            holdings=[stored_holding(0), stored_holding(1, quantity=0)]),),
        (stored_entry(holdings=[stored_holding(0), stored_holding(0)]),),
        (stored_entry(holdings=[stored_holding(0), stored_holding(1),
                                stored_holding(0)]),),
    ],
    "parse_portfolio_json": [
        (stored_text(),), (stored_text([]),), ("",), ("  \n",),
        ("{oops",), ("[]",), ("5",), ("null",),
        ('{"portfolios": []}',), (stored_text(version="1"),),
        (stored_text(version=True),), (stored_text(version=1.0),),
        (stored_text(version=2),), (stored_text(version=0),),
        (stored_text(version=-4),),
        ('{"version": 1}',), (stored_text(portfolios="x"),),
        (stored_text([stored_entry("P" + str(i)) for i in range(10)]),),
        (stored_text([stored_entry("P" + str(i)) for i in range(11)]),),
        (stored_text([stored_entry(), stored_entry("Other")]),),
        (stored_text([5]),),
        (stored_text([stored_entry(), 5]),),
        (stored_text([stored_entry(), stored_entry("Other"),
                      stored_entry(base_currency="X")]),),
        (stored_text([stored_entry(), stored_entry("main")]),),
        (stored_text([stored_entry(), stored_entry()]),),
        (stored_text([stored_entry("Main"), stored_entry("Other"),
                      stored_entry("OTHER")]),),
        ('{"version": 1, "portfolios": [], "x": ' + "9" * 5000 + "}",),
        ("[" * 100000,),
    ],
}


def run_pure(function, arguments):
    """Return the result of a function that needs no files."""
    try:
        return repr(function(*arguments))
    except Exception as error:
        return type(error).__name__


def run_save(function, scenario):
    """Run save_portfolios for a scenario, return what it did.

    A scenario is (portfolios, path kind, patch). The result is the code,
    the text of the saved file and the names of files left in the folder.
    """
    portfolios, path_kind, patch = scenario
    with tempfile.TemporaryDirectory() as folder:
        saved = os.path.join(folder, "saved.json")
        path = {"new": saved, "existing": saved, "read-only": saved,
                "directory": folder, "no folder": os.path.join(
                    folder, "nope", "saved.json"),
                "name only": "saved.json", "null": saved + "\x00",
                "none": None, "blank": "  "}[path_kind]
        if path_kind in ("existing", "read-only"):
            with open(saved, "w") as handle:
                handle.write("old")
        with contextlib.ExitStack() as stack:
            if patch == "read-only":
                stack.enter_context(mock.patch(
                    "os.access", side_effect=lambda p, mode: False
                    if mode == os.W_OK else True))
            if patch == "open fails":
                stack.enter_context(mock.patch.dict(
                    function.__globals__, {"open": mock.Mock(
                        side_effect=OSError)}))
            if patch == "dump fails":
                stack.enter_context(mock.patch(
                    "json.dump", side_effect=OSError))
            if patch == "replace fails":
                stack.enter_context(mock.patch(
                    "os.replace", side_effect=OSError))
            if path_kind == "name only":
                before = os.getcwd()
                os.chdir(folder)
                stack.callback(os.chdir, before)
            try:
                code = function(portfolios, path)
            except Exception as error:
                code = type(error).__name__
        content = None
        if os.path.isfile(saved):
            with open(saved, encoding="utf-8") as handle:
                content = handle.read()
        return code, content, sorted(os.listdir(folder))


def run_load(function, scenario):
    """Run load_portfolios for a scenario, return its result.

    A scenario is (file content, path kind, patch).
    """
    content, path_kind, patch = scenario
    with tempfile.TemporaryDirectory() as folder:
        names = {"json": "a.json", "JSON": "a.JSON", "Json": "a.Json",
                 "txt": "a.txt", "bare": "json", "jsonx": "a.jsonx"}
        path = {"none": None, "blank": "  ",
                "missing": os.path.join(folder, "a.json"),
                "directory": os.path.join(folder, "d.json")}.get(path_kind)
        if path_kind in names:
            path = os.path.join(folder, names[path_kind])
            with open(path, "wb") as handle:
                handle.write(content)
        if path_kind == "directory":
            os.mkdir(path)
        with contextlib.ExitStack() as stack:
            if patch == "open fails":
                stack.enter_context(mock.patch.dict(
                    function.__globals__, {"open": mock.Mock(
                        side_effect=OSError)}))
            try:
                return repr(function(path))
            except Exception as error:
                return type(error).__name__


VALID = stored_text().encode()
BOM = b"\xef\xbb\xbf"
SAVE_SETS = {
    "none": {}, "one": {"Main": make_portfolio()},
    "two": {"Main": make_portfolio(),
            "Kids": make_portfolio("Kids", "JISA", "USD", 3)},
    "ten": {"P" + str(i): make_portfolio("P" + str(i), count=1)
            for i in range(10)},
    "eleven": {"P" + str(i): make_portfolio("P" + str(i), count=0)
               for i in range(11)},
    "list": [make_portfolio()], "text": "Main",
    "bad first": {"Main": "x", "Kids": make_portfolio("Kids")},
    "bad second": {"Main": make_portfolio(), "Kids": "x"},
    "wrong key": {"Other": make_portfolio()},
    "wrong second key": {"Main": make_portfolio(),
                         "Other": make_portfolio("Kids")},
}
SAVE_INPUTS = [
    (SAVE_SETS["one"], "new", ""), (SAVE_SETS["none"], "new", ""),
    (SAVE_SETS["two"], "new", ""), (SAVE_SETS["ten"], "new", ""),
    (SAVE_SETS["eleven"], "new", ""), (SAVE_SETS["one"], "existing", ""),
    (SAVE_SETS["one"], "name only", ""),
    (SAVE_SETS["one"], "directory", ""),
    (SAVE_SETS["one"], "no folder", ""),
    (SAVE_SETS["one"], "read-only", "read-only"),
    (SAVE_SETS["one"], "existing", "read-only"),
    (SAVE_SETS["one"], "new", "read-only"),
    (SAVE_SETS["one"], "none", ""), (SAVE_SETS["one"], "blank", ""),
    (SAVE_SETS["list"], "new", ""), (SAVE_SETS["text"], "new", ""),
    (SAVE_SETS["bad first"], "new", ""),
    (SAVE_SETS["bad second"], "new", ""),
    (SAVE_SETS["wrong key"], "new", ""),
    (SAVE_SETS["wrong second key"], "new", ""),
    (SAVE_SETS["one"], "new", "open fails"),
    (SAVE_SETS["one"], "existing", "dump fails"),
    (SAVE_SETS["one"], "new", "replace fails"),
    (SAVE_SETS["one"], "null", ""),
    (SAVE_SETS["bad second"], "directory", ""),
    (SAVE_SETS["one"], "no folder", "read-only"),
]
LOAD_INPUTS = [
    (VALID, "json", ""), (VALID, "JSON", ""), (VALID, "Json", ""),
    (VALID, "txt", ""), (VALID, "bare", ""), (VALID, "jsonx", ""),
    (VALID, "missing", ""), (VALID, "directory", ""),
    (VALID, "none", ""), (VALID, "blank", ""),
    (b"", "json", ""), (b" ", "json", ""),
    (b" " * 1_000_000, "json", ""), (b" " * 1_000_001, "json", ""),
    (b"\xff\xfe\xfa", "json", ""), (BOM + VALID, "json", ""),
    (VALID, "json", "open fails"), (b"{oops", "json", ""),
    (stored_text(version=2).encode(), "json", ""),
    (b"x", "json", ""),
]
INPUTS = {
    "save_portfolios": SAVE_INPUTS, "load_portfolios": LOAD_INPUTS}
RUNNERS = {"save_portfolios": run_save, "load_portfolios": run_load}


def inputs_for(function_name):
    """Return the test inputs and the runner for a function."""
    if function_name in INPUTS:
        return INPUTS[function_name], RUNNERS[function_name]
    return PURE_INPUTS[function_name], run_pure


def make_mutant(function_name, original, mutated):
    """Return the function with one piece of code replaced."""
    source = inspect.getsource(getattr(portfolio_module, function_name))
    if source.count(original) != 1:
        raise AssertionError("Expected one match for: " + original)
    namespace = dict(vars(portfolio_module))
    exec(source.replace(original, mutated), namespace)
    return namespace[function_name]


def is_killed(function_name, mutant):
    """Return True if any input separates the mutant from the original."""
    original = getattr(portfolio_module, function_name)
    inputs, run = inputs_for(function_name)
    return any(run(mutant, item) != run(original, item) for item in inputs)


class TestMutation(unittest.TestCase):
    """Runs every mutant against the test inputs."""

    def test_original_functions_give_the_expected_results(self):
        """Sanity check of the harness on the original functions."""
        module = portfolio_module
        self.assertEqual(
            "('OK', Holding(symbol='S0', asset_type='etf', quantity=2, "
            "average_cost=3.5))",
            run_pure(module.holding_from_dict, PURE_INPUTS[
                "holding_from_dict"][0]))
        self.assertEqual(
            "('EMPTY_FILE', {})",
            run_pure(module.parse_portfolio_json, ("",)))
        code, content, left = run_save(
            module.save_portfolios, (SAVE_SETS["none"], "new", ""))
        self.assertEqual(
            ("OK", ["saved.json"]), (code, left))
        self.assertEqual({"version": 1, "portfolios": []},
                         json.loads(content))
        self.assertEqual(
            "('OK', {})", run_load(
                module.load_portfolios,
                (stored_text([]).encode(), "json", "")))

    def test_every_mutant_applies_to_exactly_one_place(self):
        """Each original piece of code is found once in its function."""
        for function, number, _, original, mutated in MUTANTS:
            with self.subTest(function=function, mutant=number):
                make_mutant(function, original, mutated)

    def test_every_mutant_is_killed(self):
        """Mutation score is 100%: all non-equivalent mutants are killed."""
        survivors = []
        for function, number, operator, original, mutated in MUTANTS:
            if (function, number) in EQUIVALENT:
                continue
            with self.subTest(function=function, mutant=number,
                              operator=operator):
                if not is_killed(
                        function, make_mutant(function, original, mutated)):
                    survivors.append((function, number))
        self.assertEqual([], survivors)

    def test_equivalent_mutants_really_are_equivalent(self):
        """No test input separates them from the original."""
        for function, number, _, original, mutated in MUTANTS:
            if (function, number) not in EQUIVALENT:
                continue
            with self.subTest(function=function, mutant=number):
                self.assertFalse(is_killed(
                    function, make_mutant(function, original, mutated)))

    def test_score(self):
        """Killed / (total - equivalent) must be 1."""
        live = [m for m in MUTANTS if (m[0], m[1]) not in EQUIVALENT]
        killed = sum(
            1 for function, _, _, original, mutated in live
            if is_killed(function,
                         make_mutant(function, original, mutated)))
        self.assertEqual(len(live), killed)


if __name__ == "__main__":
    unittest.main()
