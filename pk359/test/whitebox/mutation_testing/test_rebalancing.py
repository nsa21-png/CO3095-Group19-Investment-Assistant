"""White-box tests: mutation testing (user story #18).

Tool: unittest. Each mutant is a copy of suggest_rebalancing with one
small fault, made with these operators: ROR relational operator
replacement, COR conditional operator replacement, AOR arithmetic operator
replacement, UOI unary operator insertion or removal, SVR scalar variable
replacement, CRP constant replacement and MCD method call deletion
(taking a call such as abs(), round() or float() out of the code). A
mutant is killed when at least one test input gives a different result
from the original function. The result is compared as text (repr), so
that 100 and 100.0 are told apart.

Mutation score = killed / (total - equivalent). The score is checked by
test_every_mutant_is_killed, and the equivalent mutants (which no input
can tell apart from the original) are listed in EQUIVALENT with the reason.
"""

import inspect
import unittest

from investment_assistant import portfolio as portfolio_module
from investment_assistant.portfolio import Holding, Portfolio

R = "suggest_rebalancing"

# Number, function, operator, original code, mutated code.
MUTANTS = [
    (1, R, "UOI", 'if code != OK:', 'if code == OK:'),
    (2, R, "SVR", 'return code, None\n    if (',
     'return "OK", None\n    if ('),
    (3, R, "SVR", 'return code, None\n    if (',
     'return "NO_PORTFOLIO", None\n    if ('),
    (4, R, "SVR", 'return code, None\n    if (',
     'return code, report\n    if ('),
    (5, R, "SVR", 'detect_imbalance(portfolio, targets, tolerance)',
     'detect_imbalance(portfolio, targets)'),
    (6, R, "SVR", 'detect_imbalance(portfolio, targets, tolerance)',
     'detect_imbalance(portfolio, targets, min_trade)'),
    (7, R, "SVR", 'tolerance=0, min_trade=0', 'tolerance=5, min_trade=0'),
    (8, R, "SVR", 'tolerance=0, min_trade=0', 'tolerance=0, min_trade=1'),
    (9, R, "UOI", 'if (not is_finite_number(min_trade)',
     'if (is_finite_number(min_trade)'),
    (10, R, "COR", 'not is_finite_number(min_trade) or min_trade < 0',
     'not is_finite_number(min_trade) and min_trade < 0'),
    (11, R, "ROR", 'min_trade < 0', 'min_trade <= 0'),
    (12, R, "ROR", 'min_trade < 0', 'min_trade > 0'),
    (13, R, "CRP", 'min_trade < 0', 'min_trade < 1'),
    (14, R, "UOI", 'min_trade < 0', '-min_trade < 0'),
    (15, R, "COR", 'or min_trade > MAX_AMOUNT', 'and min_trade > MAX_AMOUNT'),
    (16, R, "ROR", 'min_trade > MAX_AMOUNT', 'min_trade >= MAX_AMOUNT'),
    (17, R, "ROR", 'min_trade > MAX_AMOUNT', 'min_trade < MAX_AMOUNT'),
    (18, R, "SVR", 'min_trade > MAX_AMOUNT', 'min_trade > MAX_TOLERANCE'),
    (19, R, "SVR", 'return "MIN_TRADE_INVALID", None',
     'return "TOLERANCE_INVALID", None'),
    (20, R, "SVR", 'return "MIN_TRADE_INVALID", None', 'return OK, None'),
    (21, R, "UOI", 'if row["status"] == "ok":', 'if row["status"] != "ok":'),
    (22, R, "SVR", 'if row["status"] == "ok":', 'if row["status"] == "over":'),
    (23, R, "SVR", 'if row["status"] == "ok":',
     'if row["status"] == "under":'),
    (24, R, "MCD", 'if row["status"] == "ok":\n            continue',
     'if row["status"] == "ok":\n            pass'),
    (25, R, "AOR", 'report["value"] * row["target"] / 100',
     'report["value"] / row["target"] / 100'),
    (26, R, "AOR", 'report["value"] * row["target"] / 100',
     'report["value"] * row["target"] * 100'),
    (27, R, "AOR", 'report["value"] * row["target"] / 100',
     'report["value"] + row["target"] / 100'),
    (28, R, "CRP", 'row["target"] / 100', 'row["target"] / 10'),
    (29, R, "SVR", 'report["value"] * row["target"]',
     'row["value"] * row["target"]'),
    (30, R, "SVR", 'report["value"] * row["target"]',
     'report["value"] * row["weight"]'),
    (31, R, "AOR", 'round(target_value - row["value"], 2)',
     'round(target_value + row["value"], 2)'),
    (32, R, "AOR", 'round(target_value - row["value"], 2)',
     'round(row["value"] - target_value, 2)'),
    (33, R, "SVR", 'round(target_value - row["value"], 2)',
     'round(target_value - report["value"], 2)'),
    (34, R, "CRP", 'round(target_value - row["value"], 2)',
     'round(target_value - row["value"], 1)'),
    (35, R, "MCD", 'round(target_value - row["value"], 2)',
     'target_value - row["value"]'),
    (36, R, "ROR", 'if amount == 0 or', 'if amount != 0 or'),
    (37, R, "ROR", 'if amount == 0 or', 'if amount <= 0 or'),
    (38, R, "CRP", 'if amount == 0 or', 'if amount == 1 or'),
    (39, R, "COR", 'amount == 0 or abs(amount) < min_trade',
     'amount == 0 and abs(amount) < min_trade'),
    (40, R, "UOI", 'amount == 0 or abs(amount) < min_trade',
     'amount != 0 or abs(amount) < min_trade'),
    (41, R, "ROR", 'abs(amount) < min_trade', 'abs(amount) <= min_trade'),
    (42, R, "ROR", 'abs(amount) < min_trade', 'abs(amount) > min_trade'),
    (43, R, "MCD", 'abs(amount) < min_trade', 'amount < min_trade'),
    (44, R, "SVR", 'abs(amount) < min_trade',
     'abs(amount) < report["tolerance"]'),
    (45, R, "MCD", 'abs(amount) < min_trade:\n            continue',
     'abs(amount) < min_trade:\n            pass'),
    (46, R, "SVR", '"asset_type": row["asset_type"],',
     '"asset_type": row["status"],'),
    (47, R, "ROR", '"buy" if amount > 0 else "sell"',
     '"buy" if amount < 0 else "sell"'),
    (48, R, "ROR", '"buy" if amount > 0 else "sell"',
     '"buy" if amount >= 0 else "sell"'),
    (49, R, "SVR", '"buy" if amount > 0 else "sell"',
     '"sell" if amount > 0 else "buy"'),
    (50, R, "MCD", '"amount": abs(amount),', '"amount": amount,'),
    (51, R, "MCD", '"current_value": float(row["value"]),',
     '"current_value": row["value"],'),
    (52, R, "SVR", '"current_value": float(row["value"]),',
     '"current_value": float(report["value"]),'),
    (53, R, "SVR", '"target_value": round(target_value, 2),',
     '"target_value": round(amount, 2),'),
    (54, R, "MCD", '"target_value": round(target_value, 2),',
     '"target_value": target_value,'),
    (55, R, "CRP", '"target_value": round(target_value, 2),',
     '"target_value": round(target_value, 1),'),
    (56, R, "SVR", '"weight": row["weight"],', '"weight": row["target"],'),
    (57, R, "SVR", '"target": row["target"],\n        })',
     '"target": row["weight"],\n        })'),
    (58, R, "MCD", 'trades.append({', 'trades.extend({'),
    (59, R, "MCD",
     'trades.sort(key=lambda trade: (\n        trade["action"] !'
     '= "sell", -trade["amount"], trade["asset_type"]))',
     'pass'),
    (60, R, "ROR", 'trade["action"] != "sell"', 'trade["action"] == "sell"'),
    (61, R, "SVR", 'trade["action"] != "sell"', 'trade["action"] != "buy"'),
    (62, R, "UOI", '-trade["amount"]', 'trade["amount"]'),
    (63, R, "SVR", 'trade["asset_type"]))', '0))'),
    (64, R, "SVR", '-trade["amount"], trade["asset_type"]))',
     '-trade["amount"], trade["action"]))'),
    (65, R, "ROR", 't["action"] == "sell"]', 't["action"] != "sell"]'),
    (66, R, "SVR", 't["action"] == "sell"]', 't["action"] == "buy"]'),
    (67, R, "ROR", 't["action"] == "buy"]', 't["action"] != "buy"]'),
    (68, R, "SVR", 'buys = [t["amount"]', 'buys = [t["asset_type"]'),
    (69, R, "SVR", 'sum(sells, 0.0)', 'sum(buys, 0.0)'),
    (70, R, "SVR", 'sum(buys, 0.0)', 'sum(sells, 0.0)'),
    (71, R, "CRP", 'sum(sells, 0.0)', 'sum(sells, 1.0)'),
    (72, R, "CRP", 'sum(buys, 0.0)', 'sum(buys, 1.0)'),
    (73, R, "MCD", 'sum(sells, 0.0)', 'sum(sells)'),
    (74, R, "MCD", 'round(sum(sells, 0.0), 2)', 'sum(sells, 0.0)'),
    (75, R, "MCD", 'round(sum(buys, 0.0), 2)', 'sum(buys, 0.0)'),
    (76, R, "CRP", 'round(sum(sells, 0.0), 2)', 'round(sum(sells, 0.0), 1)'),
    (77, R, "CRP", 'round(sum(buys, 0.0), 2)', 'round(sum(buys, 0.0), 1)'),
    (78, R, "SVR", '"currency": report["currency"]', '"currency": "GBP"'),
    (79, R, "SVR", '"value": report["value"],', '"value": sell_total,'),
    (80, R, "SVR", '"tolerance": report["tolerance"],',
     '"tolerance": tolerance,'),
    (81, R, "SVR", '"tolerance": report["tolerance"],',
     '"tolerance": float(min_trade),'),
    (82, R, "MCD", '"min_trade": float(min_trade),',
     '"min_trade": min_trade,'),
    (83, R, "SVR", '"min_trade": float(min_trade),',
     '"min_trade": float(tolerance),'),
    (84, R, "SVR", '"trades": trades,', '"trades": [],'),
    (85, R, "UOI", '"balanced": not trades,', '"balanced": bool(trades),'),
    (86, R, "SVR", '"sell_total": sell_total,', '"sell_total": buy_total,'),
    (87, R, "SVR", '"buy_total": buy_total,', '"buy_total": sell_total,'),
    (88, R, "AOR", 'round(buy_total - sell_total, 2)',
     'round(sell_total - buy_total, 2)'),
    (89, R, "AOR", 'round(buy_total - sell_total, 2)',
     'round(buy_total + sell_total, 2)'),
    (90, R, "MCD", 'round(buy_total - sell_total, 2)',
     'buy_total - sell_total'),
    (91, R, "CRP", 'round(buy_total - sell_total, 2)',
     'round(buy_total - sell_total, 1)'),
    (92, R, "SVR", '"unpriced": report["unpriced"]', '"unpriced": []'),
]

# Numbers of mutants that no input can tell apart from the original.
EQUIVALENT = {
    4: (
        'the report is None whenever the code is not OK, so '
        'returning it gives the same pair'),
    48: (
        'amount is never 0 here, because a trade of nothing is '
        'skipped before this line'),
}

INF = float("inf")
NAN = float("nan")

# Stock 600, bond 300 and cash 100 (whole numbers, so the values are ints)
M3 = [("A", "stock", 6, 100), ("B", "bond", 3, 100), ("C", "cash", 100, None)]
ON = {"stock": 50, "bond": 30, "cash": 20}
# etf 500, bond 300 and cash 200 (float prices)
H3 = [("A", "etf", 50, 10.0), ("B", "bond", 30, 10.0),
      ("C", "cash", 200, None)]
H3_ON = {"etf": 50, "bond": 30, "cash": 20}
H3_UNPRICED = [("A", "etf", 50, 10.0), ("B", "bond", 30, None),
               ("C", "cash", 200, None)]
FIVE = [("S", "stock", 1, 500), ("E", "etf", 1, 300),
        ("B", "bond", 1, 100), ("C", "cash", 100, None)]
FIVE_T = {"stock": 40, "etf": 10, "bond": 30, "cash": 20}
SIX = [("S", "stock", 1, 100), ("E", "etf", 1, 100),
       ("F", "fund", 1, 100), ("B", "bond", 1, 100),
       ("C", "cash", 100, None), ("X", "crypto", 1, 100)]
THREE_EQ = [("A", "stock", 1, 100), ("B", "bond", 1, 100),
            ("C", "etf", 1, 100)]
DEFAULT = "default"
# Rows, currency, targets, gap and smallest trade ("default": not given).
# Rows None means no portfolio.
INPUTS_R = [
    (None, "GBP", ON, 0, 0), (None, "GBP", "bad", "bad", "bad"),
    (M3, "GBP", ON, DEFAULT, DEFAULT), (M3, "GBP", ON, 0, DEFAULT),
    (M3, "GBP", ON, 0, 0), (M3, "USD", ON, 0, 0),
    (M3, "EUR", ON, 5, 0), (M3, "GBP", ON, 5, 5),
    (M3, "GBP", "stock", 0, 0), (M3, "GBP", {}, 0, 0),
    (M3, "GBP", {"gold": 100}, 0, 0), (M3, "GBP", {"stock": 90}, 0, 0),
    (M3, "GBP", None, "bad", "bad"),
    ([], "GBP", ON, 0, 0), ([], "GBP", ON, "bad", 0),
    ([], "GBP", ON, 0, "bad"), ([("A", "stock", 0, 10.0)], "GBP", ON, 0, 0),
    (M3, "GBP", ON, "5", 0), (M3, "GBP", ON, None, 0),
    (M3, "GBP", ON, True, 0), (M3, "GBP", ON, -1, 0),
    (M3, "GBP", ON, 50, 0), (M3, "GBP", ON, 50.01, 0),
    (M3, "GBP", ON, 9.99, 0), (M3, "GBP", ON, 10, 0),
    (M3, "GBP", ON, 10.01, 0), (M3, "GBP", ON, 0.5, 0),
    (M3, "GBP", ON, 0, "5"), (M3, "GBP", ON, 0, None),
    (M3, "GBP", ON, 0, True), (M3, "GBP", ON, 0, False),
    (M3, "GBP", ON, 0, -1), (M3, "GBP", ON, 0, -0.01),
    (M3, "GBP", ON, 0, 0.01), (M3, "GBP", ON, 0, 1),
    (M3, "GBP", ON, 0, 99.99), (M3, "GBP", ON, 0, 100),
    (M3, "GBP", ON, 0, 100.01), (M3, "GBP", ON, 0, 101),
    (M3, "GBP", ON, 0, 10 ** 12), (M3, "GBP", ON, 0, 10 ** 12 + 1),
    (M3, "GBP", ON, 0, 1e12), (M3, "GBP", ON, 0, 1e13),
    (M3, "GBP", ON, 0, 50), (M3, "GBP", ON, 0, NAN),
    (M3, "GBP", ON, 0, INF), (M3, "GBP", ON, 0, [5]),
    (M3, "GBP", ON, 5, -1), (M3, "GBP", ON, -1, -1),
    (M3, "GBP", ON, 0, 2), (M3, "GBP", ON, 3, 2.5),
    (M3, "GBP", {"stock": 54, "bond": 33, "cash": 13}, 5, 0),
    (M3, "GBP", {"stock": 54, "bond": 33, "cash": 13}, 2, 0),
    (M3, "GBP", {"stock": 57, "bond": 28, "cash": 15}, 3, 0),
    (M3, "GBP", {"stock": 60, "bond": 30, "cash": 10}, 0, 0),
    (M3, "GBP", {"stock": 50, "bond": 30, "cash": 10, "etf": 10}, 0, 0),
    (M3, "GBP", {"stock": 40, "etf": 30, "cash": 30}, 0, 50),
    (M3, "GBP", {"stock": 100}, 0, 0), (M3, "GBP", {"crypto": 100}, 0, 0),
    (H3, "GBP", H3_ON, 0, 0), (H3, "GBP", H3_ON, 5, 0),
    (H3, "GBP", {"etf": 30, "bond": 50, "cash": 20}, 0, 0),
    (H3, "GBP", {"etf": 30, "bond": 50, "cash": 20}, 0, 100),
    (H3, "GBP", {"etf": 30, "bond": 50, "cash": 20}, 0, 100.01),
    (H3, "GBP", {"etf": 30, "bond": 50, "cash": 20}, 19.99, 0),
    (H3, "GBP", {"etf": 30, "bond": 50, "cash": 20}, 20, 0),
    (H3, "GBP", {"etf": 70, "bond": 20, "cash": 10}, 0, 0),
    (H3, "GBP", {"etf": 60, "bond": 40}, 0, 0),
    (H3, "GBP", {"stock": 100}, 0, 0),
    (H3_UNPRICED, "GBP", H3_ON, 0, 0),
    (H3_UNPRICED, "GBP", {"etf": 100}, 0, 0),
    (FIVE, "GBP", FIVE_T, 0, 0), (FIVE, "GBP", FIVE_T, 0, 150),
    (FIVE, "GBP", FIVE_T, 0, 200), (FIVE, "GBP", FIVE_T, 0, 201),
    (FIVE, "GBP", FIVE_T, 5, 0),
    (SIX, "GBP", {"stock": 30, "etf": 10, "fund": 20, "bond": 15,
                  "cash": 5, "crypto": 20}, 0, 0),
    (SIX, "GBP", {"stock": 0, "etf": 0, "fund": 0, "bond": 0, "cash": 0,
                  "crypto": 100}, 0, 0),
    (SIX, "GBP", {"stock": 100}, 0, 0),
    (SIX, "GBP", {"stock": 16.67, "etf": 16.67, "fund": 16.67,
                  "bond": 16.67, "cash": 16.66, "crypto": 16.66}, 0, 0),
    (THREE_EQ, "GBP", {"stock": 20, "bond": 40, "etf": 40}, 0, 0),
    (THREE_EQ, "GBP", {"stock": 60, "bond": 20, "etf": 20}, 0, 0),
    ([("S0", "bond", 1, 0.04), ("S1", "etf", 1, 0.1),
      ("S2", "fund", 1, 0.07)], "GBP",
     {"bond": 53.87, "etf": 30.75, "fund": 15.38}, 0, 0),
    ([("S0", "crypto", 1, 0.09), ("S1", "etf", 1, 0.31),
      ("S2", "stock", 1, 0.1)], "GBP",
     {"crypto": 1.39, "etf": 69.78, "stock": 28.83}, 0, 0),
    ([("A", "stock", 1, 0.1), ("B", "bond", 1, 0.2), ("C", "etf", 1, 0.7)],
     "GBP", {"etf": 100}, 0, 0),
    ([("A", "stock", 1, 0.5)], "GBP", {"stock": 99.99, "cash": 0.01}, 0, 0),
    ([("A", "stock", 1, 40)], "GBP", {"stock": 99.99, "cash": 0.01}, 0, 0),
    ([("A", "stock", 1, 100)], "GBP", {"stock": 99.99, "cash": 0.01}, 0, 0),
    ([("A", "stock", 1, 100)], "GBP", {"stock": 33.33, "cash": 66.67}, 0, 0),
    ([("A", "stock", 1, 1.0)], "GBP",
     {"stock": 70, "etf": 10, "bond": 20}, 0, 0),
    ([("A", "stock", 1, 3.0), ("B", "bond", 1, 3.0), ("C", "cash", 1, None)],
     "GBP", {"stock": 33.33, "bond": 33.33, "cash": 33.34}, 0, 0),
    ([("A", "stock", 1, 3.0), ("B", "bond", 2, 3.0)], "GBP",
     {"stock": 10, "bond": 90}, 0, 0),
    ([("A", "stock", 3, 7.0), ("B", "bond", 3, 11.0),
      ("C", "fund", 7, 13.0)], "EUR",
     {"stock": 10, "bond": 20, "fund": 30, "etf": 40}, 3, 1),
    ([("A", "stock", 10, 10.0), ("B", "stock", 10, 30.0),
      ("C", "cash", 100, None)], "GBP", {"stock": 60, "cash": 40}, 0, 0),
    ([("A", "stock", 1, 0.07)], "GBP", {"stock": 50, "cash": 50}, 0, 0),
    ([("A", "stock", 3, 0.07), ("B", "cash", 1, None)], "GBP",
     {"stock": 33.33, "cash": 66.67}, 0, 0),
    ([("A", "cash", 0.1, None), ("B", "cash", 0.2, None)], "GBP",
     {"cash": 50, "etf": 50}, 0, 0),
    ([("A", "stock", 1, 1.0)], "GBP", {"stock": 99.95, "cash": 0.05}, 0, 0),
    ([("A", "stock", 7, 2.0), ("B", "bond", 1, 0.33)], "GBP",
     {"stock": 33.33, "bond": 33.33, "etf": 33.34}, 0, 0),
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
    rows, currency, targets, gap, smallest = case
    portfolio = build(rows, currency)
    arguments = [portfolio, targets]
    if gap != DEFAULT:
        arguments.append(gap)
        if smallest != DEFAULT:
            arguments.append(smallest)
    return safe(lambda: function(*arguments))


INPUTS = {R: INPUTS_R}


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

    def test_original_function_gives_the_expected_results(self):
        """Sanity check of some inputs on the original function."""
        code, report = portfolio_module.suggest_rebalancing(
            build(M3, "GBP"), ON)
        self.assertEqual("OK", code)
        self.assertEqual(
            [("sell", "stock", 100.0), ("buy", "cash", 100.0)],
            [(t["action"], t["asset_type"], t["amount"])
             for t in report["trades"]])
        self.assertEqual(
            "MIN_TRADE_INVALID",
            portfolio_module.suggest_rebalancing(
                build(M3, "GBP"), ON, 0, -1)[0])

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
