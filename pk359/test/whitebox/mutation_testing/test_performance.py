"""White-box tests: mutation testing (user story #15).

Tool: unittest. Each mutant is a copy of value_holding or
portfolio_performance with one small fault, made with these operators: ROR
relational operator replacement, COR conditional operator replacement, AOR
arithmetic operator replacement, UOI unary operator insertion or removal,
SVR scalar variable replacement, CRP constant replacement and MCD method
call deletion (taking a call such as sorted() out of an expression). A
mutant is killed when at least one test input gives a different result
from the original function.

Mutation score = killed / (total - equivalent). The score is checked by
test_every_mutant_is_killed, and the equivalent mutants (which no input
can tell apart from the original) are listed in EQUIVALENT with the reason.
"""

import inspect
import unittest

from investment_assistant import portfolio as portfolio_module
from investment_assistant.portfolio import Holding, Portfolio

V = "value_holding"
P = "portfolio_performance"

# Number, function, operator, original code, mutated code.
MUTANTS = [
    (1, V, "AOR", "cost = holding.quantity * holding.average_cost",
     "cost = holding.quantity + holding.average_cost"),
    (2, V, "AOR", "cost = holding.quantity * holding.average_cost",
     "cost = holding.quantity - holding.average_cost"),
    (3, V, "CRP", "priced = True", "priced = False"),
    (4, V, "ROR", 'holding.asset_type == "cash"',
     'holding.asset_type != "cash"'),
    (5, V, "CRP", "price = 1.0", "price = 2.0"),
    (6, V, "UOI", "not is_finite_number(price)", "is_finite_number(price)"),
    (7, V, "COR", "or price <= 0", "and price <= 0"),
    (8, V, "ROR", "price <= 0", "price < 0"),
    (9, V, "ROR", "price <= 0", "price >= 0"),
    (10, V, "CRP", "price <= 0", "price <= 1"),
    (11, V, "COR", "price <= 0\n            or not",
     "price <= 0\n            and not"),
    (12, V, "UOI", "or not math.isfinite(", "or math.isfinite("),
    (13, V, "AOR", "math.isfinite(holding.quantity * price)",
     "math.isfinite(holding.quantity + price)"),
    (14, V, "SVR", "price = holding.average_cost", "price = 0.0"),
    (15, V, "CRP", "priced = False", "priced = True"),
    (16, V, "AOR", "value = holding.quantity * price",
     "value = holding.quantity + price"),
    (17, V, "AOR", "gain = value - cost", "gain = value + cost"),
    (18, V, "SVR", '"price": price,', '"price": holding.average_cost,'),
    (19, V, "CRP", '"cost": round(cost, 2)', '"cost": round(cost, 1)'),
    (20, V, "CRP", '"value": round(value, 2)', '"value": round(value, 3)'),
    (21, V, "CRP", '"gain": round(gain, 2)', '"gain": round(gain, 3)'),
    (22, V, "SVR", '"gain": round(gain, 2)', '"gain": round(value, 2)'),
    (23, V, "AOR", "gain / cost * 100", "gain / cost * 10"),
    (24, V, "AOR", "gain / cost * 100", "gain / cost + 100"),
    (25, V, "CRP", "round(gain / cost * 100, 2)",
     "round(gain / cost * 100, 1)"),
    (26, V, "ROR", "if cost > 0 else None", "if cost >= 0 else None"),
    (27, V, "ROR", "if cost > 0 else None", "if cost < 0 else None"),
    (28, V, "SVR", '"symbol": holding.symbol',
     '"symbol": holding.asset_type'),
    (29, V, "SVR", '"quantity": holding.quantity', '"quantity": cost'),
    (30, P, "ROR", "portfolio is None", "portfolio is not None"),
    (31, P, "UOI", "if not portfolio.holdings:", "if portfolio.holdings:"),
    (32, P, "SVR", 'return "NO_PORTFOLIO", None',
     'return "NO_PORTFOLIO", {}'),
    (33, P, "SVR", 'return "EMPTY_PORTFOLIO", None',
     'return "NO_PORTFOLIO", None'),
    (34, P, "SVR", "portfolio.prices.get(holding.symbol)",
     "portfolio.prices.get(holding.asset_type)"),
    (35, P, "SVR",
     "value_holding(holding, portfolio.prices.get(holding.symbol))",
     "value_holding(holding, None)"),
    (36, P, "UOI", '(-row["value"], row["symbol"])',
     '(row["value"], row["symbol"])'),
    (37, P, "SVR", '(-row["value"], row["symbol"])',
     '(-row["value"], row["asset_type"])'),
    (38, P, "SVR", 'sum(row["cost"] for row in rows)',
     'sum(row["value"] for row in rows)'),
    (39, P, "CRP", 'cost = round(sum(row["cost"] for row in rows), 2)',
     'cost = round(sum(row["cost"] for row in rows), 1)'),
    (40, P, "SVR", 'sum(row["value"] for row in rows)',
     'sum(row["cost"] for row in rows)'),
    (41, P, "CRP", 'value = round(sum(row["value"] for row in rows), 2)',
     'value = round(sum(row["value"] for row in rows), 1)'),
    (42, P, "SVR", "best = worst = None", "best = worst = rows[0]"),
    (43, P, "ROR", "if value > 0 else 0.0", "if value >= 0 else 0.0"),
    (44, P, "CRP", "if value > 0 else 0.0", "if value > 0 else 1.0"),
    (45, P, "AOR", 'row["value"] / value * 100', 'row["value"] / value * 10'),
    (46, P, "CRP", 'round(row["value"] / value * 100, 2)',
     'round(row["value"] / value * 100, 1)'),
    (47, P, "UOI", 'if not row["priced"]:', 'if row["priced"]:'),
    (48, P, "SVR", 'unpriced.append(row["symbol"])',
     'unpriced.append(row["asset_type"])'),
    (49, P, "ROR", 'row["asset_type"] != "cash"',
     'row["asset_type"] == "cash"'),
    (50, P, "COR", 'and row["gain_percent"] is not None',
     'or row["gain_percent"] is not None'),
    (51, P, "ROR", 'row["gain_percent"] is not None',
     'row["gain_percent"] is None'),
    (52, P, "COR", "best is None or", "best is None and"),
    (53, P, "ROR", 'row["gain_percent"] > best',
     'row["gain_percent"] >= best'),
    (54, P, "ROR", 'row["gain_percent"] > best',
     'row["gain_percent"] < best'),
    (55, P, "SVR", "best = row\n", "best = rows[0]\n"),
    (56, P, "COR", "worst is None or", "worst is None and"),
    (57, P, "ROR", 'row["gain_percent"] < worst',
     'row["gain_percent"] <= worst'),
    (58, P, "ROR", 'row["gain_percent"] < worst',
     'row["gain_percent"] > worst'),
    (59, P, "SVR", "worst = row\n", "worst = rows[0]\n"),
    (60, P, "AOR", "gain = round(value - cost, 2)",
     "gain = round(value + cost, 2)"),
    (61, P, "CRP", "gain = round(value - cost, 2)",
     "gain = round(value - cost, 1)"),
    (62, P, "ROR", "if cost > 0 else None", "if cost >= 0 else None"),
    (63, P, "AOR", "gain / cost * 100", "gain / cost * 10"),
    (64, P, "SVR", '"currency": portfolio.base_currency',
     '"currency": portfolio.name'),
    (65, P, "SVR", 'best["symbol"] if best else None',
     'best["symbol"] if worst else None'),
    (66, P, "SVR", '"best": best["symbol"]', '"best": worst["symbol"]'),
    (67, P, "UOI", "if best else None", "if not best else None"),
    (68, P, "SVR", '"worst": worst["symbol"]', '"worst": best["symbol"]'),
    (69, P, "UOI", "if worst else None", "if not worst else None"),
    (70, P, "MCD", "sorted(unpriced)", "unpriced"),
]

# Numbers of mutants that no input can tell apart from the original.
# 65: best and worst are always both set or both None. The first row that
#     can be best is also the first that can be worst, so "if best" and
#     "if worst" give the same answer.
EQUIVALENT = [65]


def make(*holdings, **prices):
    """Return a portfolio of (symbol, type, quantity, cost) tuples."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol, kind, quantity, cost in holdings:
        portfolio.holdings[symbol] = Holding(symbol, kind, quantity, cost)
    portfolio.prices.update(prices)
    return portfolio


# (type, quantity, average cost, price) for value_holding.
HOLDING_INPUTS = [
    ("stock", 4, 10.0, None), ("stock", 4, 10.0, 15.0),
    ("stock", 4, 10.0, 5.0), ("stock", 4, 10.0, 10.0),
    ("stock", 4, 10.0, 0), ("stock", 4, 10.0, -1), ("stock", 4, 10.0, 0.5),
    ("stock", 4, 10.0, 1), ("stock", 4, 10.0, 1.5), ("stock", 4, 10.0, "5"),
    ("stock", 4, 10.0, True), ("stock", 4, 10.0, float("inf")),
    ("stock", 4, 10.0, float("nan")), ("stock", 4, 10.0, 1e308),
    ("stock", 1, 10.0, 1.7976931348623157e308), ("stock", 4, 10.0, 10 ** 400),
    ("stock", 4, 0.0, 5.0), ("stock", 4, 0.0, None),
    ("stock", 2.5, 3.333, 4.4449), ("stock", 3, 2.0, 2.3333),
    ("stock", 0.3, 0.3, 0.4441), ("stock", 7, 1.113, 1.0149),
    ("cash", 4, 1.0, None), ("cash", 4, 1.0, 9), ("cash", 4, 0.0, 9),
    ("cash", 2.5, 1.0, 0.0), ("bond", 3, 100.0, 90.25),
]
# Portfolios for portfolio_performance.
PORTFOLIO_INPUTS = [
    None,
    make(),
    make(("VUSA", "etf", 10, 10.0), VUSA=12.0),
    make(("VUSA", "etf", 10, 10.0)),
    make(("VUSA", "etf", 10, 10.0), ("AAPL", "stock", 2, 150.0),
         ("GILT", "bond", 5, 100.0), ("CASH", "cash", 50, 1.0),
         VUSA=12.0, AAPL=120.0),
    make(("A", "stock", 1, 10.0), ("B", "stock", 1, 10.0),
         ("C", "stock", 1, 10.0), ("D", "stock", 1, 10.0),
         A=20.0, B=15.0, C=5.0),
    make(("X", "stock", 1, 30.0), ("Y", "stock", 1, 10.0),
         ("Z", "stock", 1, 20.0), X=30.0, Y=20.0, Z=10.0),
    make(("A", "stock", 1, 10.0), ("B", "stock", 1, 10.0), A=12.0, B=12.0),
    make(("A", "stock", 1, 10.0), ("B", "stock", 2, 5.0),
         ("C", "stock", 1, 10.0), A=12.0, B=6.0, C=12.0),
    make(("A", "stock", 1, 10.0), ("B", "stock", 1, 10.0), A=9.0, B=9.0),
    make(("B", "stock", 1, 10.0), ("A", "stock", 1, 10.0), B=30.0, A=20.0),
    make(("B", "stock", 1, 10.0), ("A", "stock", 1, 10.0), B=20.0, A=11.0),
    make(("A", "stock", 1, 10.0), ("B", "stock", 1, 10.0), A=11.0, B=30.0),
    make(("ZED", "bond", 1, 5.0), ("ABE", "stock", 1, 5.0)),
    make(("ZED", "stock", 1, 5.0), ("ABE", "bond", 1, 5.0)),
    make(("CASH", "cash", 5, 1.0)),
    make(("A", "stock", 1, 1.0), ("Z", "stock", 1, 100.0)),
    make(("CASH", "cash", 5, 1.0), ("A", "stock", 1, 9.0), A=9.0),
    make(("CASH", "cash", 5, 1.0), ("A", "stock", 1, 9.0), A=20.0),
    make(("A", "stock", 1, 0.0), A=3.0),
    make(("A", "stock", 1, 0.0), ("B", "stock", 1, 10.0), A=3.0, B=11.0),
    make(("A", "stock", 1, 10.0), A=5e-324),
    make(("A", "stock", 1, 10.0), ("B", "stock", 1, 10.0), A=0.0049,
         B=0.0049),
    make(("A", "stock", 1, 10.0), A=9.0),
    make(("A", "stock", 3, 1.113), ("B", "stock", 3, 2.227),
         ("C", "stock", 7, 1.0149), A=1.9999, B=2.3333, C=1.0149),
    make(("A", "stock", 1, 10.0), ("B", "stock", 1, 10.0),
         ("C", "stock", 1, 10.0), A=5.0, B=8.0, C=7.0),
    make(("A", "stock", 3, 7.77), ("B", "stock", 3, 3.33),
         ("C", "stock", 1, 20.5), A=8.123, B=4.456, C=19.999),
    make(("B", "stock", 1, 10.0), ("A", "stock", 1, 10.0),
         ("C", "stock", 1, 10.0), A=15.0, B=12.0, C=15.0),
    make(("A", "stock", 1, 10.0), ("B", "stock", 1, 10.0),
         ("C", "stock", 1, 10.0), A=12.0, B=12.0, C=15.0),
    make(("A", "stock", 1, 10.0), ("B", "stock", 1, 10.0),
         ("C", "stock", 1, 10.0), A=15.0, B=12.0, C=12.0),
    make(("A", "stock", 1, 10.0), ("B", "stock", 1, 10.0),
         ("C", "stock", 1, 10.0), A=12.0, B=15.0, C=10.0),
]


def holding_summary(function, case):
    """Return the row for a holding, or the name of the error."""
    kind, quantity, cost, price = case
    try:
        return function(Holding("X", kind, quantity, cost), price)
    except (TypeError, AttributeError, ValueError, OverflowError,
            ZeroDivisionError) as error:
        return type(error).__name__


def portfolio_summary(function, portfolio):
    """Return the result for a portfolio, or the name of the error."""
    try:
        return function(portfolio)
    except (TypeError, AttributeError, ValueError, OverflowError,
            ZeroDivisionError) as error:
        return type(error).__name__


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
    if name == V:
        return any(
            holding_summary(mutant, case) != holding_summary(original, case)
            for case in HOLDING_INPUTS)
    # portfolio_performance calls value_holding from the namespace, so the
    # mutant of portfolio_performance uses the real value_holding.
    return any(
        portfolio_summary(mutant, portfolio)
        != portfolio_summary(original, portfolio)
        for portfolio in PORTFOLIO_INPUTS)


class TestMutation(unittest.TestCase):
    """Runs every mutant against the test inputs."""

    def test_original_functions_give_the_expected_results(self):
        """Sanity check of some inputs on the original functions."""
        row = holding_summary(portfolio_module.value_holding,
                              ("stock", 4, 10.0, 15.0))
        self.assertEqual((60.0, 20.0, 50.0), (
            row["value"], row["gain"], row["gain_percent"]))
        self.assertEqual(
            ("EMPTY_PORTFOLIO", None),
            portfolio_summary(portfolio_module.portfolio_performance,
                              PORTFOLIO_INPUTS[1]))
        code, report = portfolio_summary(
            portfolio_module.portfolio_performance, PORTFOLIO_INPUTS[4])
        self.assertEqual(("OK", "VUSA", "AAPL"), (
            code, report["best"], report["worst"]))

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
