"""White-box tests: mutation testing.

Tool: unittest. Each mutant is a copy of add_holding with one small fault,
made with these operators: ROR relational operator replacement, COR
conditional operator replacement, AOR arithmetic operator replacement, UOI
unary operator insertion or removal, SVR scalar variable replacement and
MCD method call deletion (taking .strip() or .upper() out of an
expression). A mutant is killed when at least one test input gives a
different result from the original function.

Mutation score = killed / (total - equivalent). The score is checked by
test_every_mutant_is_killed, and the equivalent mutants (which no input
can tell apart from the original) are listed in EQUIVALENT.
"""

import inspect
import unittest

from investment_assistant import portfolio as portfolio_module
from investment_assistant.portfolio import Holding, Portfolio

# Number, operator, original code, mutated code.
MUTANTS = [
    (1, "ROR", "portfolio is None", "portfolio is not None"),
    (2, "UOI", "not isinstance(symbol, str)", "isinstance(symbol, str)"),
    (3, "MCD", "symbol.strip().upper()", "symbol.strip()"),
    (4, "MCD", "symbol.strip().upper()", "symbol.upper()"),
    (5, "ROR", "fullmatch(clean_symbol) is None",
     "fullmatch(clean_symbol) is not None"),
    (6, "UOI", "asset_type not in ASSET_TYPES", "asset_type in ASSET_TYPES"),
    (7, "ROR", 'asset_type == "crypto" and', 'asset_type != "crypto" and'),
    (8, "UOI", "account_type in WRAPPER_ACCOUNTS",
     "account_type not in WRAPPER_ACCOUNTS"),
    (9, "COR", 'asset_type == "crypto" and', 'asset_type == "crypto" or'),
    (10, "UOI", "not is_positive_number(quantity)",
     "is_positive_number(quantity)"),
    (11, "ROR", 'asset_type == "bond" and', 'asset_type != "bond" and'),
    (12, "COR", 'asset_type == "bond" and', 'asset_type == "bond" or'),
    (13, "ROR", "quantity != int(quantity)", "quantity == int(quantity)"),
    (14, "UOI", "not is_positive_number(unit_price)",
     "is_positive_number(unit_price)"),
    (15, "UOI", "currency not in SUPPORTED_CURRENCIES",
     "currency in SUPPORTED_CURRENCIES"),
    (16, "ROR", "currency != portfolio.base_currency",
     "currency == portfolio.base_currency"),
    (17, "UOI", "not is_positive_number(fx_rate)",
     "is_positive_number(fx_rate)"),
    (18, "AOR", "cost = unit_price * fx_rate", "cost = unit_price / fx_rate"),
    (19, "SVR", "cost = unit_price\n    if currency",
     "cost = quantity\n    if currency"),
    (20, "ROR", "existing is None", "existing is not None"),
    (21, "ROR", "len(portfolio.holdings) >= MAX_HOLDINGS",
     "len(portfolio.holdings) > MAX_HOLDINGS"),
    (22, "SVR", "Holding(clean_symbol, asset_type, quantity, cost)",
     "Holding(clean_symbol, asset_type, cost, quantity)"),
    (23, "SVR", "portfolio.holdings[clean_symbol] = holding",
     "portfolio.holdings[symbol] = holding"),
    (24, "ROR", "existing.asset_type != asset_type",
     "existing.asset_type == asset_type"),
    (25, "AOR", "existing.quantity + quantity",
     "existing.quantity - quantity"),
    (26, "AOR", "existing.quantity * existing.average_cost + quantity * cost",
     "existing.quantity * existing.average_cost - quantity * cost"),
    (27, "SVR", ") / total_quantity", ") / quantity"),
    (28, "SVR", "existing.quantity = total_quantity",
     "existing.quantity = quantity"),
    (29, "SVR", "return OK, existing", "return OK, None"),
    (30, "SVR", "(\n        existing.quantity * existing.average_cost",
     "(\n        existing.quantity * cost"),
]

# Numbers of mutants that no input can tell apart from the original.
EQUIVALENT = []


def make_portfolio(account, setup):
    """Return a GBP portfolio set up as the input needs."""
    portfolio = Portfolio("Main", account, "GBP")
    if setup == "fifty":
        for i in range(50):
            portfolio.holdings["S" + str(i)] = Holding(
                "S" + str(i), "stock", 1, 1.0)
    elif setup == "held":
        portfolio.holdings["VUSA"] = Holding("VUSA", "stock", 5, 30.0)
    return portfolio


# Each input is (account, setup, arguments after the portfolio).
TEST_INPUTS = [
    ("GIA", "empty", ("VUSA", "stock", 10, 50.0)),
    ("GIA", "empty", ("  vusa ", "stock", 10, 50.0)),
    ("GIA", "empty", ("vusa", "stock", 10, 50.0)),
    ("GIA", "empty", (5, "stock", 10, 50.0)),
    ("GIA", "empty", ("A B", "stock", 10, 50.0)),
    ("GIA", "empty", ("VUSA", "gold", 10, 50.0)),
    ("GIA", "empty", ("BTC", "crypto", 1, 50.0)),
    ("ISA", "empty", ("BTC", "crypto", 1, 50.0)),
    ("SIPP", "empty", ("VUSA", "stock", 1, 50.0)),
    ("GIA", "empty", ("VUSA", "stock", 0, 50.0)),
    ("GIA", "empty", ("VUSA", "stock", 2.5, 50.0)),
    ("GIA", "empty", ("GILT", "bond", 3, 50.0)),
    ("GIA", "empty", ("GILT", "bond", 3.5, 50.0)),
    ("GIA", "empty", ("VUSA", "stock", 10, 0)),
    ("GIA", "empty", ("VUSA", "stock", 10, 50.0, "JPY", 1)),
    ("GIA", "empty", ("VUSA", "stock", 10, 50.0, "USD", None)),
    ("GIA", "empty", ("VUSA", "stock", 10, 50.0, "USD", 0)),
    ("GIA", "empty", ("VUSA", "stock", 10, 50.0, "USD", 0.8)),
    ("GIA", "empty", ("VUSA", "stock", 10, 50.0, "GBP", 0.8)),
    ("GIA", "empty", ("VUSA", "stock", 4, 25.0)),
    ("GIA", "fifty", ("VUSA", "stock", 10, 50.0)),
    ("GIA", "fifty", ("S0", "stock", 10, 50.0)),
    ("GIA", "held", ("VUSA", "etf", 10, 50.0)),
    ("GIA", "held", ("VUSA", "stock", 10, 50.0)),
    ("GIA", "held", ("VUSA", "stock", 10, 50.0, "USD", 0.8)),
]


def summary(function, account, setup, arguments):
    """Return the code, the holding's fields and the portfolio's holdings."""
    portfolio = make_portfolio(account, setup)
    try:
        code, holding = function(portfolio, *arguments)
    except (TypeError, ZeroDivisionError, AttributeError) as error:
        return type(error).__name__
    fields = None
    if holding is not None:
        fields = (holding.symbol, holding.asset_type, holding.quantity,
                  round(holding.average_cost, 6))
    held = sorted(
        (key, h.asset_type, h.quantity, round(h.average_cost, 6))
        for key, h in portfolio.holdings.items())
    return code, fields, held


def make_mutant(original, mutated):
    """Return add_holding with one piece of code replaced."""
    source = inspect.getsource(portfolio_module.add_holding)
    if source.count(original) != 1:
        raise AssertionError("Expected one match for: " + original)
    namespace = dict(vars(portfolio_module))
    exec(source.replace(original, mutated), namespace)
    return namespace["add_holding"]


def is_killed(mutant):
    """Return True if any input separates the mutant from the original."""
    return any(
        summary(mutant, account, setup, arguments)
        != summary(
            portfolio_module.add_holding, account, setup, arguments)
        for account, setup, arguments in TEST_INPUTS)


class TestMutation(unittest.TestCase):
    """Runs every mutant against the test inputs."""

    def test_original_function_gives_the_expected_results(self):
        """Sanity check of three inputs on the original function."""
        original = portfolio_module.add_holding
        code, fields, held = summary(original, *TEST_INPUTS[0])
        self.assertEqual("OK", code)
        self.assertEqual(("VUSA", "stock", 10, 50.0), fields)
        self.assertEqual([("VUSA", "stock", 10, 50.0)], held)
        self.assertEqual(
            "CRYPTO_NOT_ALLOWED", summary(original, *TEST_INPUTS[7])[0])
        code, fields, _ = summary(original, *TEST_INPUTS[23])
        self.assertEqual(("OK", ("VUSA", "stock", 15, 43.333333)),
                         (code, fields))

    def test_every_mutant_is_killed(self):
        """Mutation score is 100%: all non-equivalent mutants are killed."""
        survivors = []
        for number, operator, original, mutated in MUTANTS:
            if number in EQUIVALENT:
                continue
            with self.subTest(mutant=number, operator=operator):
                if not is_killed(make_mutant(original, mutated)):
                    survivors.append(number)
        self.assertEqual([], survivors)

    def test_score(self):
        """Killed / (total - equivalent) must be 1."""
        killed = sum(
            1 for number, _, original, mutated in MUTANTS
            if number not in EQUIVALENT
            and is_killed(make_mutant(original, mutated)))
        self.assertEqual(len(MUTANTS) - len(EQUIVALENT), killed)


if __name__ == "__main__":
    unittest.main()
