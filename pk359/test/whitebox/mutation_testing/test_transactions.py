"""White-box tests: mutation testing.

Tool: unittest. Each mutant is a copy of one of the five functions with
one small fault, made with these operators: ROR relational operator
replacement, COR conditional operator replacement, AOR arithmetic operator
replacement, UOI unary operator insertion or removal, SVR scalar variable
replacement, CRP constant replacement and MCD method call deletion (taking
.strip() or .lower() out of an expression). A mutant is killed when at
least one test input gives a different result from the original function.

Mutation score = killed / (total - equivalent). The score is checked by
test_every_mutant_is_killed, and the equivalent mutants (which no input
can tell apart from the original) are listed in EQUIVALENT with the reason.
"""

import inspect
import unittest

from investment_assistant import portfolio as portfolio_module
from investment_assistant.portfolio import Holding, Portfolio

# Number, function, operator, original code, mutated code.
MUTANTS = [
    (1, "is_finite_number", "COR",
     "isinstance(value, bool) or not", "isinstance(value, bool) and not"),
    (2, "is_finite_number", "UOI",
     "not isinstance(value, (int, float))",
     "isinstance(value, (int, float))"),
    (3, "is_finite_number", "CRP", "(int, float)", "(int,)"),
    (4, "is_finite_number", "SVR",
     "return math.isfinite(value)", "return True"),
    (5, "is_finite_number", "CRP",
     "except OverflowError:\n        return False",
     "except OverflowError:\n        return True"),
    (6, "find_holding", "ROR", "portfolio is None", "portfolio is not None"),
    (7, "find_holding", "UOI", "not isinstance(symbol, str)",
     "isinstance(symbol, str)"),
    (8, "find_holding", "MCD", "symbol.strip().upper()", "symbol.strip()"),
    (9, "find_holding", "MCD", "symbol.strip().upper()", "symbol.upper()"),
    (10, "find_holding", "ROR", "holding is None", "holding is not None"),
    (11, "find_holding", "SVR", "return OK, holding", "return OK, None"),
    (12, "change_cash", "ROR", "portfolio is None", "portfolio is not None"),
    (13, "change_cash", "UOI", "not is_finite_number(amount)",
     "is_finite_number(amount)"),
    (14, "change_cash", "CRP", "round(amount, 8)", "round(amount, 7)"),
    (15, "change_cash", "CRP", "round(amount, 8)", "round(amount, 9)"),
    (16, "change_cash", "ROR", "amount == 0 or", "amount != 0 or"),
    (17, "change_cash", "COR", "amount == 0 or abs", "amount == 0 and abs"),
    (18, "change_cash", "ROR", "abs(amount) > MAX_AMOUNT",
     "abs(amount) >= MAX_AMOUNT"),
    (19, "change_cash", "SVR", "abs(amount) > MAX_AMOUNT",
     "amount > MAX_AMOUNT"),
    (20, "change_cash", "ROR", "cash is not None and", "cash is None and"),
    (21, "change_cash", "COR", "cash is not None and", "cash is not None or"),
    (22, "change_cash", "ROR", 'cash.asset_type != "cash"',
     'cash.asset_type == "cash"'),
    (23, "change_cash", "ROR", "if cash is None:", "if cash is not None:"),
    (24, "change_cash", "ROR", "if amount < 0:", "if amount > 0:"),
    (25, "change_cash", "ROR", "if amount < 0:", "if amount <= 0:"),
    (26, "change_cash", "ROR", "len(portfolio.holdings) >= MAX_HOLDINGS",
     "len(portfolio.holdings) > MAX_HOLDINGS"),
    (27, "change_cash", "CRP", 'Holding(CASH_SYMBOL, "cash", 0, 1.0)',
     'Holding(CASH_SYMBOL, "cash", 1, 1.0)'),
    (28, "change_cash", "CRP", 'Holding(CASH_SYMBOL, "cash", 0, 1.0)',
     'Holding(CASH_SYMBOL, "cash", 0, 2.0)'),
    (29, "change_cash", "AOR", "cash.quantity + amount",
     "cash.quantity - amount"),
    (30, "change_cash", "CRP", "round(cash.quantity + amount, 8)",
     "round(cash.quantity + amount, 7)"),
    (31, "change_cash", "ROR", "new_total < 0", "new_total <= 0"),
    (32, "change_cash", "ROR", "new_total < 0", "new_total > 0"),
    (33, "change_cash", "SVR", "cash.quantity = new_total",
     "cash.quantity = amount"),
    (34, "change_cash", "ROR", "new_total == 0", "new_total != 0"),
    (35, "change_cash", "SVR", "del portfolio.holdings[CASH_SYMBOL]",
     "pass"),
    (36, "change_cash", "SVR", "return OK, cash", "return OK, None"),
    (37, "sell_holding", "ROR", "code != OK", "code == OK"),
    (38, "sell_holding", "UOI", "not is_finite_number(quantity)",
     "is_finite_number(quantity)"),
    (39, "sell_holding", "COR", "or round(quantity, 8) <= 0",
     "and round(quantity, 8) <= 0"),
    (40, "sell_holding", "ROR", "round(quantity, 8) <= 0",
     "round(quantity, 8) < 0"),
    (41, "sell_holding", "CRP", "round(quantity, 8) <= 0",
     "round(quantity, 7) <= 0"),
    (42, "sell_holding", "ROR", 'holding.asset_type == "cash"',
     'holding.asset_type != "cash"'),
    (43, "sell_holding", "ROR", 'holding.asset_type == "bond" and',
     'holding.asset_type != "bond" and'),
    (44, "sell_holding", "COR", "and quantity != int(quantity)",
     "or quantity != int(quantity)"),
    (45, "sell_holding", "ROR", "quantity != int(quantity)",
     "quantity == int(quantity)"),
    (46, "sell_holding", "AOR", "holding.quantity - quantity, 8",
     "holding.quantity + quantity, 8"),
    (47, "sell_holding", "CRP", "round(holding.quantity - quantity, 8)",
     "round(holding.quantity - quantity, 7)"),
    (48, "sell_holding", "ROR", "remaining < 0", "remaining <= 0"),
    (49, "sell_holding", "ROR", "remaining == 0", "remaining != 0"),
    (50, "sell_holding", "CRP", "holding.quantity = 0\n",
     "holding.quantity = 1\n"),
    (51, "sell_holding", "SVR", "del portfolio.holdings[holding.symbol]",
     "pass"),
    (52, "sell_holding", "SVR", "holding.quantity = remaining",
     "holding.quantity = quantity"),
    (53, "apply_transaction", "ROR", "portfolio is None",
     "portfolio is not None"),
    (54, "apply_transaction", "UOI", "not isinstance(transaction, dict)",
     "isinstance(transaction, dict)"),
    (55, "apply_transaction", "UOI", "not isinstance(kind, str)",
     "isinstance(kind, str)"),
    (56, "apply_transaction", "MCD", "kind.strip().lower()", "kind.lower()"),
    (57, "apply_transaction", "MCD", "kind.strip().lower()", "kind.strip()"),
    (58, "apply_transaction", "UOI", "kind not in TRANSACTION_TYPES",
     "kind in TRANSACTION_TYPES"),
    (59, "apply_transaction", "ROR", 'kind == "buy"', 'kind != "buy"'),
    (60, "apply_transaction", "ROR",
     'transaction.get("asset_type") == "cash"',
     'transaction.get("asset_type") != "cash"'),
    (61, "apply_transaction", "SVR",
     'transaction.get("quantity"),\n            transaction.get("price"),',
     'transaction.get("price"),\n            transaction.get("quantity"),'),
    (62, "apply_transaction", "CRP",
     'transaction.get("currency", portfolio.base_currency)',
     'transaction.get("currency", "USD")'),
    (63, "apply_transaction", "ROR", 'kind == "sell"', 'kind != "sell"'),
    (64, "apply_transaction", "SVR",
     'portfolio, transaction.get("symbol"), transaction.get("quantity"))',
     'portfolio, transaction.get("quantity"), transaction.get("symbol"))'),
    (65, "apply_transaction", "ROR", 'kind == "dividend"',
     'kind != "dividend"'),
    (66, "apply_transaction", "ROR", "if code != OK:", "if code == OK:"),
    (67, "apply_transaction", "ROR",
     'holding.asset_type == "cash":\n            return "DIVIDEND',
     'holding.asset_type != "cash":\n            return "DIVIDEND'),
    (68, "apply_transaction", "UOI", "not is_finite_number(amount) or",
     "is_finite_number(amount) or"),
    (69, "apply_transaction", "COR", "not is_finite_number(amount) or",
     "not is_finite_number(amount) and"),
    (70, "apply_transaction", "ROR", "amount <= 0:", "amount < 0:"),
    (71, "apply_transaction", "ROR", 'kind == "withdrawal"',
     'kind != "withdrawal"'),
    (72, "apply_transaction", "AOR", "amount = -amount", "amount = amount"),
    (73, "apply_transaction", "SVR", "return change_cash(portfolio, amount)",
     "return change_cash(portfolio, -amount)"),
]

# Numbers of mutants that no input can tell apart from the original.
# 25: amount is never 0 at that point, so < 0 and <= 0 agree.
# 70: an amount of 0 is refused later, by change_cash, with the same code
#     and the same result, so < 0 and <= 0 agree.
EQUIVALENT = [25, 70]


def make_portfolio(setup):
    """Return a GBP portfolio set up as the input needs."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    held = {
        "vusa": [("VUSA", "etf", 10, 10.0)],
        "bond": [("GILT", "bond", 5, 100.0)],
        "cash": [("CASH", "cash", 100, 1.0)],
        "cash_and_vusa": [("CASH", "cash", 100, 1.0),
                          ("VUSA", "etf", 10, 10.0)],
        "cash_stock": [("CASH", "stock", 100, 1.0)],
        "one": [("A", "stock", 1, 1.0)],
    }.get(setup, [])
    for symbol, asset_type, quantity, cost in held:
        portfolio.holdings[symbol] = Holding(
            symbol, asset_type, quantity, cost)
    count = {"fifty": 50, "fortynine": 49, "fifty_cash": 49}.get(setup, 0)
    for index in range(count):
        portfolio.holdings["S" + str(index)] = Holding(
            "S" + str(index), "stock", 1, 1.0)
    if setup == "fifty_cash":
        portfolio.holdings["CASH"] = Holding("CASH", "cash", 100, 1.0)
    return portfolio


def buy(**fields):
    """Return a buy transaction with fields changed."""
    transaction = {"type": "buy", "symbol": "NEW", "asset_type": "stock",
                   "quantity": 2, "price": 3.0}
    transaction.update(fields)
    return transaction


# Function, setup, arguments after the portfolio.
TEST_INPUTS = [
    ("is_finite_number", "empty", (5,)),
    ("is_finite_number", "empty", (2.5,)),
    ("is_finite_number", "empty", (True,)),
    ("is_finite_number", "empty", ("5",)),
    ("is_finite_number", "empty", (None,)),
    ("is_finite_number", "empty", (float("inf"),)),
    ("is_finite_number", "empty", (10 ** 400,)),
    ("find_holding", "vusa", ("VUSA",)),
    ("find_holding", "vusa", ("  vusa ",)),
    ("find_holding", "vusa", ("vusa",)),
    ("find_holding", "vusa", ("  VUSA",)),
    ("find_holding", "vusa", ("AAPL",)),
    ("find_holding", "vusa", (5,)),
    ("find_holding", "none", ("VUSA",)),
    ("change_cash", "empty", (10,)),
    ("change_cash", "empty", (-10,)),
    ("change_cash", "empty", (0,)),
    ("change_cash", "empty", (None,)),
    ("change_cash", "empty", (True,)),
    ("change_cash", "empty", (1e-8,)),
    ("change_cash", "empty", (-1e-8,)),
    ("change_cash", "empty", (4e-9,)),
    ("change_cash", "empty", (1.5e-8,)),
    ("change_cash", "empty", (1.123456789,)),
    ("change_cash", "empty", (10 ** 12,)),
    ("change_cash", "empty", (-10 ** 12,)),
    ("change_cash", "empty", (10 ** 12 + 1,)),
    ("change_cash", "empty", (-10 ** 12 - 1,)),
    ("change_cash", "cash", (-10 ** 12 - 1,)),
    ("change_cash", "cash", (25,)),
    ("change_cash", "cash", (-25,)),
    ("change_cash", "cash", (-100,)),
    ("change_cash", "cash", (-100.00000001,)),
    ("change_cash", "cash", (-99.99999999,)),
    ("change_cash", "cash", (0.00000001,)),
    ("change_cash", "cash", (0.1,)),
    ("change_cash", "cash_stock", (10,)),
    ("change_cash", "cash_stock", (-10,)),
    ("change_cash", "fifty", (10,)),
    ("change_cash", "fortynine", (10,)),
    ("change_cash", "fifty_cash", (10,)),
    ("sell_holding", "vusa", ("VUSA", 4)),
    ("sell_holding", "vusa", (" vusa ", 4)),
    ("sell_holding", "vusa", ("vusa", 4)),
    ("sell_holding", "vusa", ("VUSA", 10)),
    ("sell_holding", "vusa", ("VUSA", 10.00000001)),
    ("sell_holding", "vusa", ("VUSA", 10.000000001)),
    ("sell_holding", "vusa", ("VUSA", 9.99999999)),
    ("sell_holding", "vusa", ("VUSA", 11)),
    ("sell_holding", "vusa", ("VUSA", 0)),
    ("sell_holding", "vusa", ("VUSA", -1)),
    ("sell_holding", "vusa", ("VUSA", 1e-8)),
    ("sell_holding", "vusa", ("VUSA", 1e-9)),
    ("sell_holding", "vusa", ("VUSA", 4e-9)),
    ("sell_holding", "vusa", ("VUSA", 2.5)),
    ("sell_holding", "vusa", ("VUSA", None)),
    ("sell_holding", "vusa", ("VUSA", True)),
    ("sell_holding", "vusa", ("VUSA", float("nan"))),
    ("sell_holding", "vusa", ("VUSA", 1.123456789)),
    ("sell_holding", "vusa", ("AAPL", 1)),
    ("sell_holding", "vusa", (3, 1)),
    ("sell_holding", "none", ("VUSA", 1)),
    ("sell_holding", "bond", ("GILT", 2)),
    ("sell_holding", "bond", ("GILT", 2.0)),
    ("sell_holding", "bond", ("GILT", 2.5)),
    ("sell_holding", "bond", ("GILT", 5)),
    ("sell_holding", "cash", ("CASH", 5)),
    ("sell_holding", "one", ("A", 1)),
    ("apply_transaction", "none", ({"type": "deposit", "amount": 5},)),
    ("apply_transaction", "empty", (None,)),
    ("apply_transaction", "empty", ("buy",)),
    ("apply_transaction", "empty", ({},)),
    ("apply_transaction", "empty", ({"type": 5},)),
    ("apply_transaction", "empty", ({"type": "gift"},)),
    ("apply_transaction", "empty", (buy(),)),
    ("apply_transaction", "empty", (buy(type=" BUY "),)),
    ("apply_transaction", "empty", (buy(type="Buy"),)),
    ("apply_transaction", "empty", (buy(type="  buy"),)),
    ("apply_transaction", "empty", (buy(asset_type="cash"),)),
    ("apply_transaction", "empty", (buy(quantity=3, price=7.0),)),
    ("apply_transaction", "empty", (buy(currency="USD", fx_rate=0.5),)),
    ("apply_transaction", "empty", (buy(currency="USD"),)),
    ("apply_transaction", "empty", (buy(price=0),)),
    ("apply_transaction", "empty", (buy(symbol=None),)),
    ("apply_transaction", "vusa", (
        {"type": "sell", "symbol": "VUSA", "quantity": 4},)),
    ("apply_transaction", "vusa", (
        {"type": "SELL", "symbol": "VUSA", "quantity": 10},)),
    ("apply_transaction", "vusa", (
        {"type": "sell", "symbol": "AAPL", "quantity": 4},)),
    ("apply_transaction", "vusa", (
        {"type": "sell", "symbol": "VUSA", "quantity": 11},)),
    ("apply_transaction", "cash_and_vusa", (
        {"type": "dividend", "symbol": "VUSA", "amount": 2.5},)),
    ("apply_transaction", "cash_and_vusa", (
        {"type": "dividend", "symbol": " vusa", "amount": 2.5},)),
    ("apply_transaction", "vusa", (
        {"type": "dividend", "symbol": "VUSA", "amount": 2.5},)),
    ("apply_transaction", "vusa", (
        {"type": "dividend", "symbol": "AAPL", "amount": 2.5},)),
    ("apply_transaction", "vusa", (
        {"type": "dividend", "symbol": None, "amount": 2.5},)),
    ("apply_transaction", "cash", (
        {"type": "dividend", "symbol": "CASH", "amount": 2.5},)),
    ("apply_transaction", "vusa", (
        {"type": "dividend", "symbol": "VUSA", "amount": 0},)),
    ("apply_transaction", "vusa", (
        {"type": "dividend", "symbol": "VUSA", "amount": -2},)),
    ("apply_transaction", "vusa", (
        {"type": "dividend", "symbol": "VUSA", "amount": "2"},)),
    ("apply_transaction", "empty", ({"type": "deposit", "amount": 40},)),
    ("apply_transaction", "empty", ({"type": "deposit", "amount": 0},)),
    ("apply_transaction", "empty", ({"type": "deposit", "amount": -5},)),
    ("apply_transaction", "empty", ({"type": "deposit", "amount": "5"},)),
    ("apply_transaction", "empty", ({"type": "deposit"},)),
    ("apply_transaction", "cash", ({"type": "Deposit", "amount": 40},)),
    ("apply_transaction", "cash", ({"type": "withdrawal", "amount": 40},)),
    ("apply_transaction", "cash", ({"type": "withdrawal", "amount": 100},)),
    ("apply_transaction", "cash", ({"type": "withdrawal", "amount": 101},)),
    ("apply_transaction", "cash", ({"type": "withdrawal", "amount": -5},)),
    ("apply_transaction", "cash", ({"type": "withdrawal", "amount": 0},)),
    ("apply_transaction", "empty", ({"type": "withdrawal", "amount": 5},)),
]


def summary(name, function, setup, arguments):
    """Return the result and the holdings left in the portfolio."""
    portfolio = make_portfolio(setup)
    call = (arguments if name == "is_finite_number"
            else (portfolio,) + arguments)
    if setup == "none":
        call = (None,) + arguments
    try:
        result = function(*call)
    except (TypeError, ZeroDivisionError, AttributeError, ValueError,
            OverflowError) as error:
        return type(error).__name__
    if name == "is_finite_number":
        return result
    code, holding = result
    fields = None
    if holding is not None:
        fields = (holding.symbol, holding.asset_type, holding.quantity,
                  round(holding.average_cost, 6))
    held = sorted(
        (key, h.asset_type, h.quantity, round(h.average_cost, 6))
        for key, h in portfolio.holdings.items())
    return code, fields, held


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
    return any(
        summary(name, mutant, setup, arguments)
        != summary(name, original, setup, arguments)
        for function, setup, arguments in TEST_INPUTS if function == name)


class TestMutation(unittest.TestCase):
    """Runs every mutant against the test inputs."""

    def test_original_functions_give_the_expected_results(self):
        """Sanity check of some inputs on the original functions."""
        original = portfolio_module
        self.assertEqual(
            ("OK", ("CASH", "cash", 10, 1.0), [("CASH", "cash", 10, 1.0)]),
            summary("change_cash", original.change_cash, "empty", (10,)))
        self.assertEqual(
            ("OK", ("VUSA", "etf", 6, 10.0), [("VUSA", "etf", 6, 10.0)]),
            summary("sell_holding", original.sell_holding, "vusa",
                    ("VUSA", 4)))
        self.assertEqual(
            "OK", summary("apply_transaction", original.apply_transaction,
                          "empty", (buy(),))[0])
        self.assertFalse(original.is_finite_number(10 ** 400))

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
