"""White-box tests: mutation testing (user story #17).

Tool: unittest. Each mutant is a copy of parse_targets_text,
check_targets or detect_imbalance with one small fault, made with these
operators: ROR relational operator replacement, COR conditional operator
replacement, AOR arithmetic operator replacement, UOI unary operator
insertion or removal, SVR scalar variable replacement, CRP constant
replacement and MCD method call deletion (taking a call such as strip(),
round() or bool() out of the code). A mutant is killed when at least one
test input gives a different result from the original function. The result
is compared as text (repr), so that 100 and 100.0 are told apart.

Mutation score = killed / (total - equivalent). The score is checked by
test_every_mutant_is_killed, and the equivalent mutants (which no input
can tell apart from the original) are listed in EQUIVALENT with the reason.
"""

import inspect
import math
import unittest

from investment_assistant import portfolio as portfolio_module
from investment_assistant.portfolio import Holding, Portfolio

P = "parse_targets_text"
C = "check_targets"
D = "detect_imbalance"

# Number, function, operator, original code, mutated code.
MUTANTS = [
    (1, P, "UOI", 'if not isinstance(text, str) or not text.strip():',
     'if isinstance(text, str) or not text.strip():'),
    (2, P, "COR", 'isinstance(text, str) or not text.strip()',
     'isinstance(text, str) and not text.strip()'),
    (3, P, "UOI", 'or not text.strip():', 'or text.strip():'),
    (4, P, "MCD", 'or not text.strip():', 'or not text:'),
    (5, P, "SVR", 'return "TARGETS_TEXT_INVALID", None\n    targets = {}',
     'return "TARGETS_DUPLICATE", None\n    targets = {}'),
    (6, P, "CRP", 'text.split(",")', 'text.split(";")'),
    (7, P, "SVR", 'TARGET_PIECE_PATTERN.fullmatch(piece)',
     'TARGET_PIECE_PATTERN.match(piece)'),
    (8, P, "UOI", 'if match is None:', 'if match is not None:'),
    (9, P, "SVR", 'return "TARGETS_TEXT_INVALID", None\n        name',
     'return "TARGETS_DUPLICATE", None\n        name'),
    (10, P, "MCD", 'match.group(1).lower()', 'match.group(1)'),
    (11, P, "SVR", 'match.group(1).lower()', 'match.group(2).lower()'),
    (12, P, "UOI", 'if name in targets:', 'if name not in targets:'),
    (13, P, "SVR", 'return "TARGETS_DUPLICATE", None\n        targets',
     'return "TARGETS_TEXT_INVALID", None\n        targets'),
    (14, P, "MCD", 'float(match.group(2))', 'match.group(2)'),
    (15, P, "SVR", 'float(match.group(2))', 'float(match.group(1))'),
    (16, P, "SVR", 'return OK, targets', 'return OK, {}'),
    (17, P, "SVR", 'targets[name] = float', 'targets[piece] = float'),
    (18, C, "UOI", 'if not isinstance(targets, dict) or not targets:',
     'if isinstance(targets, dict) or not targets:'),
    (19, C, "COR", 'isinstance(targets, dict) or not targets:',
     'isinstance(targets, dict) and not targets:'),
    (20, C, "UOI", 'or not targets:', 'or targets:'),
    (21, C, "SVR", 'return "TARGETS_INVALID", None',
     'return "TARGET_TYPE_INVALID", None'),
    (22, C, "MCD", 'name.strip().lower()', 'name.lower()'),
    (23, C, "MCD", 'name.strip().lower()', 'name.strip()'),
    (24, C, "UOI", 'if isinstance(name, str) else None',
     'if not isinstance(name, str) else None'),
    (25, C, "SVR", 'else None', 'else ""'),
    (26, C, "UOI", 'if key not in ASSET_TYPES:', 'if key in ASSET_TYPES:'),
    (27, C, "SVR", 'return "TARGET_TYPE_INVALID", None',
     'return "TARGET_VALUE_INVALID", None'),
    (28, C, "UOI", 'if key in clean:', 'if key not in clean:'),
    (29, C, "SVR", 'return "TARGETS_DUPLICATE", None',
     'return "TARGET_TYPE_INVALID", None'),
    (30, C, "UOI", 'if not is_finite_number(value) or',
     'if is_finite_number(value) or'),
    (31, C, "COR", 'not is_finite_number(value) or value < 0',
     'not is_finite_number(value) and value < 0'),
    (32, C, "COR", 'value < 0 or value > 100', 'value < 0 and value > 100'),
    (33, C, "ROR", 'value < 0', 'value <= 0'),
    (34, C, "ROR", 'value < 0', 'value > 0'),
    (35, C, "CRP", 'value < 0', 'value < -1'),
    (36, C, "ROR", 'value > 100', 'value >= 100'),
    (37, C, "ROR", 'value > 100', 'value < 100'),
    (38, C, "CRP", 'value > 100', 'value > 101'),
    (39, C, "SVR", 'return "TARGET_VALUE_INVALID", None',
     'return "TARGETS_SUM_INVALID", None'),
    (40, C, "MCD", 'clean[key] = float(value)', 'clean[key] = value'),
    (41, C, "SVR", 'clean[key] = float(value)', 'clean[name] = float(value)'),
    (42, C, "MCD", 'round(abs(sum(clean.values()) - TARGET_TOTAL), 2)',
     'abs(sum(clean.values()) - TARGET_TOTAL)'),
    (43, C, "CRP", 'TARGET_TOTAL), 2)', 'TARGET_TOTAL), 1)'),
    (44, C, "MCD", 'round(abs(sum(clean.values()) - TARGET_TOTAL), 2)',
     'round(sum(clean.values()) - TARGET_TOTAL, 2)'),
    (45, C, "AOR", 'sum(clean.values()) - TARGET_TOTAL',
     'sum(clean.values()) + TARGET_TOTAL'),
    (46, C, "ROR", '> TARGET_SUM_GAP', '>= TARGET_SUM_GAP'),
    (47, C, "ROR", '> TARGET_SUM_GAP', '< TARGET_SUM_GAP'),
    (48, C, "SVR", 'return "TARGETS_SUM_INVALID", None',
     'return "TARGETS_INVALID", None'),
    (49, C, "SVR", 'return OK, clean', 'return OK, targets'),
    (50, C, "SVR", 'return OK, clean', 'return OK, {}'),
    (51, D, "ROR", 'if portfolio is None:', 'if portfolio is not None:'),
    (52, D, "SVR", 'return "NO_PORTFOLIO", None',
     'return "EMPTY_PORTFOLIO", None'),
    (53, D, "SVR", 'check_targets(targets)', 'check_targets(tolerance)'),
    (54, D, "ROR", 'if code != OK:\n        return code, None\n    if (not',
     'if code == OK:\n        return code, None\n    if (not'),
    (55, D, "SVR", 'return code, None\n    if (not',
     'return "TARGETS_INVALID", None\n    if (not'),
    (56, D, "UOI", 'if (not is_finite_number(tolerance)',
     'if (is_finite_number(tolerance)'),
    (57, D, "COR", 'not is_finite_number(tolerance) or tolerance < 0',
     'not is_finite_number(tolerance) and tolerance < 0'),
    (58, D, "COR", 'tolerance < 0\n            or tolerance > MAX_TOLERANCE',
     'tolerance < 0\n            and tolerance > MAX_TOLERANCE'),
    (59, D, "ROR", 'tolerance < 0', 'tolerance <= 0'),
    (60, D, "ROR", 'tolerance < 0', 'tolerance > 0'),
    (61, D, "CRP", 'tolerance < 0', 'tolerance < 1'),
    (62, D, "ROR", 'tolerance > MAX_TOLERANCE', 'tolerance >= MAX_TOLERANCE'),
    (63, D, "ROR", 'tolerance > MAX_TOLERANCE', 'tolerance < MAX_TOLERANCE'),
    (64, D, "SVR", 'return "TOLERANCE_INVALID", None',
     'return "TARGETS_INVALID", None'),
    (65, D, "SVR", 'portfolio_performance(portfolio)',
     'portfolio_performance(None)'),
    (66, D, "ROR", 'if code != OK:\n        return code, None\n    if report',
     'if code == OK:\n        return code, None\n    if report'),
    (67, D, "SVR", 'return code, None\n    if report',
     'return "EMPTY_PORTFOLIO", None\n    if report'),
    (68, D, "ROR", 'report["value"] <= 0', 'report["value"] < 0'),
    (69, D, "ROR", 'report["value"] <= 0', 'report["value"] >= 0'),
    (70, D, "CRP", 'report["value"] <= 0', 'report["value"] <= 1'),
    (71, D, "SVR", 'return "ZERO_VALUE", None',
     'return "EMPTY_PORTFOLIO", None'),
    (72, D, "AOR", 'held.get(row["asset_type"], 0) + row["value"]',
     'held.get(row["asset_type"], 0) - row["value"]'),
    (73, D, "CRP", 'held.get(row["asset_type"], 0) +',
     'held.get(row["asset_type"], 1) +'),
    (74, D, "SVR", 'held[row["asset_type"]] = (', 'held[row["symbol"]] = ('),
    (75, D, "MCD", 'sorted(set(held) | set(wanted))',
     'list(set(held) | set(wanted))'),
    (76, D, "COR", 'set(held) | set(wanted)', 'set(held) & set(wanted)'),
    (77, D, "SVR", 'set(held) | set(wanted)', 'set(held)'),
    (78, D, "SVR", 'set(held) | set(wanted)', 'set(wanted)'),
    (79, D, "AOR", 'held.get(asset_type, 0) / report["value"] * 100',
     'held.get(asset_type, 0) * report["value"] * 100'),
    (80, D, "CRP", 'report["value"] * 100, 2)', 'report["value"] * 10, 2)'),
    (81, D, "CRP", 'report["value"] * 100, 2)', 'report["value"] * 100, 1)'),
    (82, D, "CRP", 'held.get(asset_type, 0) / report',
     'held.get(asset_type, 1) / report'),
    (83, D, "CRP", 'wanted.get(asset_type, 0.0)',
     'wanted.get(asset_type, 1.0)'),
    (84, D, "AOR", 'round(weight - target, 2)', 'round(weight + target, 2)'),
    (85, D, "CRP", 'round(weight - target, 2)', 'round(weight - target, 1)'),
    (86, D, "AOR", 'round(weight - target, 2) + 0.0',
     'round(weight - target, 2)'),
    (87, D, "AOR", 'round(weight - target, 2) + 0.0',
     'round(weight - target, 2) + 1.0'),
    (88, D, "MCD", 'round(weight - target, 2)', 'weight - target'),
    (89, D, "ROR", 'difference > tolerance', 'difference >= tolerance'),
    (90, D, "ROR", 'difference > tolerance', 'difference < tolerance'),
    (91, D, "ROR", 'difference < -tolerance', 'difference <= -tolerance'),
    (92, D, "ROR", 'difference < -tolerance', 'difference > -tolerance'),
    (93, D, "UOI", 'difference < -tolerance', 'difference < tolerance'),
    (94, D, "SVR", 'status = "over"', 'status = "under"'),
    (95, D, "SVR", 'status = "under"', 'status = "over"'),
    (96, D, "SVR", 'status = "ok"', 'status = "over"'),
    (97, D, "ROR", 'if status != "ok":', 'if status == "ok":'),
    (98, D, "SVR", 'off_target.append(asset_type)',
     'off_target.append(status)'),
    (99, D, "MCD", 'off_target.append(asset_type)', 'pass'),
    (100, D, "SVR", '"asset_type": asset_type,', '"asset_type": status,'),
    (101, D, "CRP", 'round(held.get(asset_type, 0), 2)',
     'round(held.get(asset_type, 0), 1)'),
    (102, D, "SVR", '"value": round(held.get(asset_type, 0), 2)',
     '"value": held.get(asset_type, 0)'),
    (103, D, "SVR", '"weight": weight,', '"weight": difference,'),
    (104, D, "SVR", '"target": target,', '"target": weight,'),
    (105, D, "SVR", '"difference": difference,', '"difference": weight,'),
    (106, D, "SVR", '"status": status,', '"status": "ok",'),
    (107, D, "UOI", '"targeted": asset_type in wanted',
     '"targeted": asset_type not in wanted'),
    (108, D, "MCD",
     'rows.sort(key=lambda row: (-abs(row["difference"]), row["a'
     'sset_type"]))',
     'pass'),
    (109, D, "UOI", '(-abs(row["difference"]), row["asset_type"])',
     '(abs(row["difference"]), row["asset_type"])'),
    (110, D, "MCD", '(-abs(row["difference"]), row["asset_type"])',
     '(-row["difference"], row["asset_type"])'),
    (111, D, "SVR", '(-abs(row["difference"]), row["asset_type"])',
     '(-abs(row["difference"]), 0)'),
    (112, D, "SVR", '"currency": report["currency"]', '"currency": "GBP"'),
    (113, D, "SVR", '"value": report["value"],',
     '"value": sum(held.values()),'),
    (114, D, "MCD", 'float(tolerance)', 'tolerance'),
    (115, D, "MCD", 'bool(off_target)', 'off_target'),
    (116, D, "UOI", 'bool(off_target)', 'not bool(off_target)'),
    (117, D, "SVR", '"largest_gap_type": rows[0]["asset_type"]',
     '"largest_gap_type": rows[-1]["asset_type"]'),
    (118, D, "MCD", 'abs(rows[0]["difference"])', 'rows[0]["difference"]'),
    (119, D, "SVR", 'abs(rows[0]["difference"])',
     'abs(rows[-1]["difference"])'),
    (120, D, "SVR", '"unpriced": report["unpriced"]', '"unpriced": []'),
]

# Numbers of mutants that no input can tell apart from the original.
EQUIVALENT = {
    4: (
        'a blank text does not fit the pattern of a piece either, '
        'so it gives the same code one step later'),
    25: (
        'None and the empty text are both not asset types, so the '
        'next line refuses both in the same way'),
    67: (
        'portfolio_performance gives only NO_PORTFOLIO or '
        'EMPTY_PORTFOLIO, and NO_PORTFOLIO cannot happen here '
        'because the portfolio is not None'),
    111: (
        'the rows are added in alphabetical order and sort() '
        'keeps the order of equal keys, so the second part of the '
        'key never changes anything'),
}

INF = float("inf")
NAN = float("nan")

TEXT_INPUTS = [
    None, 5, "", "   ", "stock=100", "STOCK=100", "Stock: 60 %, bond = 40",
    "stock=60,bond=40", "stock=60;bond=40", "stock=60,bond",
    "stock=60,,bond=40", "stock=60x", "x stock=60", "stock=60,stock=40",
    "stock=60, STOCK=40", "stock=10,bond=20,stock=70", "stock==60",
    "a=1.5", "stock=33.5,bond=66.5", " stock=100 ", "cash=1e2", "stock=",
    "=5", "stock=60,bond=40,cash=0", "stock=60\nbond=40", "etf=100%",
]

TARGET_INPUTS = [
    None, {}, [], "stock", {"stock": 100}, {"STOCK": 100},
    {" stock ": 100}, {" Stock ": 60, "bond": 40}, {"gold": 100},
    {5: 100}, {None: 100}, {"": 100}, {"stock": 50, "STOCK": 50},
    {"stock": 50, " Stock": 50}, {"stock": "100"}, {"stock": None},
    {"stock": True}, {"stock": -1, "bond": 101}, {"stock": -10, "bond": 110},
    {"stock": 0, "bond": 100}, {"stock": 100.5, "bond": -0.5},
    {"stock": 101}, {"stock": -0.5, "bond": 100.5}, {"stock": NAN},
    {"stock": INF}, {"stock": 50, "bond": 40}, {"stock": 50, "bond": 60},
    {"stock": 49.95, "bond": 50}, {"stock": 49.94, "bond": 50},
    {"stock": 50, "bond": 50.05}, {"stock": 50, "bond": 50.06},
    {"stock": 49.9451, "bond": 50}, {"stock": 50.0549, "bond": 50},
    {"stock": 0}, {"stock": 0.0, "bond": 100.0},
    {"stock": 33.33, "bond": 33.33, "cash": 33.33},
    {"stock": 10, "bond": 10, "cash": 10, "etf": 10, "fund": 10,
     "crypto": 50},
    {"gold": "x"}, {"gold": 5, "stock": "x"}, {"stock": "x", "gold": 5},
    {"stock": 100, "bond": 0}, {"stock": 99.99, "bond": 0.01},
    {"stock": 60, "bond": 40}, {"stock": 60.0, "bond": 40.0},
    {"stock": 101, "bond": -1}, {"stock": 100, "bond": 100},
    {"stock": 50, "bond": 50, "cash": 10}, {"bond": 150, "cash": -50},
    {"stock": -0.5, "bond": 50, "cash": 50.5},
    {"stock": -1, "bond": 50, "cash": 51},
    {"stock": -2, "bond": 50, "cash": 52},
]

H3 = [("A", "etf", 50, 10.0), ("B", "bond", 30, 10.0),
      ("C", "cash", 200, None)]
HALF = [("A", "etf", 500, 1.0), ("B", "bond", 500, 1.0)]
NEAR = [("A", "etf", 5001, 1.0), ("B", "bond", 4999, 1.0)]
NEAR_LOW = [("A", "etf", 4999, 1.0), ("B", "bond", 5001, 1.0)]
H3_UNPRICED = [("A", "etf", 50, 10.0), ("B", "bond", 30, None),
               ("C", "cash", 200, None)]
H4 = [("A", "stock", 10, 10.0), ("B", "etf", 10, 20.0),
      ("C", "bond", 10, 30.0), ("D", "cash", 400, None)]
TWO_STOCKS = [("A", "stock", 10, 10.0), ("B", "stock", 10, 30.0),
              ("C", "cash", 100, None)]
DEFAULT = "default"
ON = {"etf": 50, "bond": 30, "cash": 20}
# Rows, currency, targets, gap ("default": the gap is not given).
# Rows None means no portfolio.
IMBALANCE_INPUTS = [
    (None, "GBP", ON, 5), (None, "GBP", "bad", "bad"),
    (H3, "GBP", ON, 5), (H3, "GBP", ON, DEFAULT), (H3, "USD", ON, 5),
    (H3, "GBP", "stock", 5), (H3, "GBP", {}, 5), (H3, "GBP", {"gold": 100}, 5),
    (H3, "GBP", {"etf": 90}, 5), (H3, "GBP", {"etf": "100"}, 5),
    (H3, "GBP", {"etf": 50, "ETF": 50}, 5), (H3, "GBP", None, "bad"),
    ([], "GBP", ON, 5), ([], "GBP", "bad", 5), ([], "GBP", ON, "bad"),
    ([("A", "stock", 0, 10.0)], "GBP", {"stock": 100}, 5),
    ([("A", "stock", 0.01, 1.0)], "GBP", {"stock": 100}, 5),
    ([("A", "stock", 1, 1.0)], "GBP", {"stock": 100}, 5),
    ([("A", "stock", 2, 1.0)], "GBP", {"stock": 100}, 5),
    (H3, "GBP", ON, "5"), (H3, "GBP", ON, None), (H3, "GBP", ON, True),
    (H3, "GBP", ON, -1), (H3, "GBP", ON, -0.01), (H3, "GBP", ON, 0),
    (H3, "GBP", ON, 0.5), (H3, "GBP", ON, 1), (H3, "GBP", ON, 50),
    (H3, "GBP", ON, 50.01), (H3, "GBP", ON, 51), (H3, "GBP", ON, NAN),
    (H3, "GBP", ON, INF), (H3, "GBP", ON, 5.5), (H3, "GBP", ON, [5]),
    (H3, "GBP", {"etf": 30, "bond": 50, "cash": 20}, 5),
    (H3, "GBP", {"etf": 30, "bond": 50, "cash": 20}, 10),
    (H3, "GBP", {"etf": 30, "bond": 50, "cash": 20}, 19.99),
    (H3, "GBP", {"etf": 30, "bond": 50, "cash": 20}, 20),
    (H3, "GBP", {"etf": 40, "bond": 35, "cash": 25}, 5),
    (H3, "GBP", {"etf": 47, "bond": 36, "cash": 17}, 5),
    (H3, "GBP", {"etf": 44, "bond": 33, "cash": 23}, 5),
    (H3, "GBP", {"etf": 70, "bond": 20, "cash": 10}, 5),
    (H3, "GBP", {"etf": 20, "bond": 40, "cash": 40}, 5),
    (H3, "GBP", {"etf": 50, "bond": 50}, 5),
    (H3, "GBP", {"etf": 40, "bond": 30, "cash": 20, "stock": 10}, 5),
    (H3, "GBP", {"etf": 60, "bond": 40}, 5),
    (H3, "GBP", {"etf": 100}, 5), (H3, "GBP", {"stock": 100}, 5),
    (H3, "GBP", {" ETF ": 50, "Bond": 30, "CASH": 20}, 5),
    (H3_UNPRICED, "GBP", ON, 5), (H3_UNPRICED, "GBP", {"etf": 100}, 0),
    (HALF, "GBP", {"etf": 45, "bond": 55}, 5),
    (HALF, "GBP", {"etf": 40, "bond": 60}, 5),
    (HALF, "GBP", {"etf": 50, "bond": 50}, 0),
    (HALF, "GBP", {"etf": 49.99, "bond": 50.01}, 0),
    (NEAR, "GBP", {"etf": 45, "bond": 55}, 5),
    (NEAR_LOW, "GBP", {"etf": 45, "bond": 55}, 5),
    (NEAR, "GBP", {"etf": 55, "bond": 45}, 5),
    (H4, "GBP", {"stock": 25, "etf": 25, "bond": 25, "cash": 25}, 0),
    (H4, "GBP", {"stock": 10, "etf": 20, "bond": 30, "cash": 40}, 1),
    (H4, "GBP", {"stock": 50, "etf": 50}, 5),
    (H4, "GBP", {"crypto": 100}, 5),
    (TWO_STOCKS, "GBP", {"stock": 80, "cash": 20}, 5),
    (TWO_STOCKS, "GBP", {"stock": 60, "cash": 40}, 5),
    ([("A", "cash", 0.1, None), ("B", "cash", 0.2, None)], "GBP",
     {"cash": 100}, 5),
    ([("A", "stock", 3, 7.0), ("B", "bond", 3, 11.0),
      ("C", "fund", 7, 13.0)], "EUR",
     {"stock": 10, "bond": 20, "fund": 30, "etf": 40}, 3),
    ([("A", "stock", 1, 3.0), ("B", "bond", 1, 3.0), ("C", "cash", 1, None)],
     "GBP", {"stock": 33.33, "bond": 33.33, "cash": 33.34}, 0),
    ([("A", "stock", 1, 3.0), ("B", "bond", 2, 3.0)], "GBP",
     {"stock": 10, "bond": 90}, 5),
    ([("A", "stock", 1, 1.0), ("B", "bond", 1, 1.0), ("C", "etf", 1, 1.0)],
     "GBP", {"stock": 33.333, "bond": 33.333, "etf": 33.334}, 5),
]


def build(rows, currency):
    """Return the portfolio that the rows describe, or None."""
    if rows is None:
        return None
    portfolio = Portfolio("Main", "GIA", currency)
    for symbol, asset_type, quantity, price in rows:
        portfolio.holdings[symbol] = Holding(
            symbol, asset_type, quantity, 1.0)
        if price is not None:
            portfolio.prices[symbol] = price
    return portfolio


def safe(call):
    """Return repr of the result of call(), or the name of its error."""
    try:
        return repr(call())
    except (TypeError, AttributeError, ValueError, OverflowError,
            ZeroDivisionError, KeyError, IndexError) as error:
        return type(error).__name__


def summary(name, function, case):
    """Return the result of the function for one input."""
    if name == P or name == C:
        return safe(lambda: function(case))
    rows, currency, targets, gap = case
    portfolio = build(rows, currency)
    if gap == DEFAULT:
        return safe(lambda: function(portfolio, targets))
    return safe(lambda: function(portfolio, targets, gap))


INPUTS = {P: TEXT_INPUTS, C: TARGET_INPUTS, D: IMBALANCE_INPUTS}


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
    return any(summary(name, mutant, case) != summary(name, original, case)
               for case in INPUTS[name])


class TestMutation(unittest.TestCase):
    """Runs every mutant against the test inputs."""

    def test_original_functions_give_the_expected_results(self):
        """Sanity check of some inputs on the original functions."""
        self.assertEqual(
            ("OK", {"stock": 60.0, "bond": 40.0}),
            portfolio_module.parse_targets_text("Stock: 60 %, bond = 40"))
        self.assertEqual(
            ("OK", {"stock": 60.0, "bond": 40.0}),
            portfolio_module.check_targets({" Stock ": 60, "bond": 40}))
        code, report = portfolio_module.detect_imbalance(
            build(H3, "GBP"), {"etf": 30, "bond": 50, "cash": 20})
        self.assertEqual("OK", code)
        self.assertEqual(["bond", "etf"], report["off_target"])
        self.assertEqual(
            ["bond", "etf", "cash"],
            [row["asset_type"] for row in report["rows"]])
        self.assertEqual(
            "TOLERANCE_INVALID",
            portfolio_module.detect_imbalance(
                build(H3, "GBP"), ON, 51)[0])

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
