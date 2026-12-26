"""White-box tests: mutation testing.

Tool: unittest. Each mutant is a copy of create_portfolio with one small
fault, made with these operators: ROR relational operator replacement, COR
conditional operator replacement, UOI unary operator insertion or removal,
SVR scalar variable replacement and MCD method call deletion (taking
.strip() or .lower() out of an expression). A mutant is killed when at
least one test input gives a different result from the original
function.

Mutation score = killed / (total - equivalent). The score is checked by
test_every_mutant_is_killed, and the equivalent mutants (which no input
can tell apart from the original) are listed in EQUIVALENT.
"""

import inspect
import unittest

from investment_assistant import portfolio as portfolio_module
from investment_assistant.portfolio import Portfolio

# Number, operator, original code, mutated code.
MUTANTS = [
    (1, "UOI", "not isinstance(name, str)", "isinstance(name, str)"),
    (2, "MCD", "name.strip()", "name"),
    (3, "ROR", 'clean_name == ""', 'clean_name != ""'),
    (4, "ROR", "len(clean_name) > MAX_NAME_LENGTH",
     "len(clean_name) >= MAX_NAME_LENGTH"),
    (5, "SVR", "len(clean_name) >", "len(name) >"),
    (6, "UOI", "account_type not in ACCOUNT_TYPES",
     "account_type in ACCOUNT_TYPES"),
    (7, "UOI", "base_currency not in SUPPORTED_CURRENCIES",
     "base_currency in SUPPORTED_CURRENCIES"),
    (8, "UOI", "not isinstance(holder_age, int)",
     "isinstance(holder_age, int)"),
    (9, "ROR", "or holder_age < 0", "or holder_age <= 0"),
    (10, "ROR", "holder_age > MAX_AGE", "holder_age >= MAX_AGE"),
    (11, "COR", "or holder_age < 0", "and holder_age < 0"),
    (12, "COR", "or holder_age > MAX_AGE", "and holder_age > MAX_AGE"),
    (13, "ROR", 'account_type == "JISA"', 'account_type != "JISA"'),
    (14, "ROR", "if holder_age >= MIN_ADULT_AGE:",
     "if holder_age > MIN_ADULT_AGE:"),
    (15, "ROR", "elif holder_age < MIN_ADULT_AGE:",
     "elif holder_age <= MIN_ADULT_AGE:"),
    (16, "ROR", "len(portfolios) >= MAX_PORTFOLIOS",
     "len(portfolios) > MAX_PORTFOLIOS"),
    (17, "MCD", "clean_name.lower() in", "clean_name in"),
    (18, "MCD", "existing.lower() for", "existing for"),
    (19, "SVR", "portfolios[clean_name] = portfolio",
     "portfolios[name] = portfolio"),
    (20, "SVR", "Portfolio(clean_name, account_type, base_currency)",
     "Portfolio(clean_name, base_currency, account_type)"),
    (21, "SVR", "return OK, portfolio", "return OK, None"),
]

# Numbers of mutants that no input can tell apart from the original.
EQUIVALENT = []


def existing(count):
    """Return count portfolios, named P0, P1 and so on."""
    return {
        "P" + str(i): Portfolio("P" + str(i), "GIA", "GBP")
        for i in range(count)
    }


# Each input is (number of existing portfolios, then the four arguments).
# Names in the existing portfolios are P0, P1 and so on.
TEST_INPUTS = [
    (0, ("Main", "GIA", "GBP", 30)),
    (0, (5, "GIA", "GBP", 30)),
    (0, ("   ", "GIA", "GBP", 30)),
    (0, ("n" * 30, "GIA", "GBP", 30)),
    (0, ("n" * 31, "GIA", "GBP", 30)),
    (0, (" " + "n" * 30 + " ", "GIA", "GBP", 30)),
    (0, ("  Main  ", "ISA", "USD", 30)),
    (0, ("Main", "XYZ", "GBP", 30)),
    (0, ("Main", "GIA", "JPY", 30)),
    (0, ("Main", "GIA", "GBP", 30.5)),
    (0, ("Main", "GIA", "GBP", -1)),
    (0, ("Main", "JISA", "GBP", 0)),
    (0, ("Main", "GIA", "GBP", 0)),
    (0, ("Main", "GIA", "GBP", 120)),
    (0, ("Main", "GIA", "GBP", 121)),
    (0, ("Kids", "JISA", "EUR", 17)),
    (0, ("Kids", "JISA", "GBP", 18)),
    (0, ("Main", "GIA", "GBP", 17)),
    (0, ("Main", "GIA", "GBP", 18)),
    (0, ("Main", "SIPP", "EUR", 200)),
    (9, ("Main", "GIA", "GBP", 30)),
    (10, ("Main", "GIA", "GBP", 30)),
    (3, ("p1", "GIA", "GBP", 30)),
    (3, ("P1", "GIA", "GBP", 30)),
    (3, ("Other", "GIA", "GBP", 30)),
]


def summary(function, count, arguments):
    """Return the code, the portfolio's fields and what the dict holds."""
    portfolios = existing(count)
    try:
        code, portfolio = function(portfolios, *arguments)
    except (TypeError, AttributeError, KeyError) as error:
        return type(error).__name__
    fields = None
    if portfolio is not None:
        fields = (portfolio.name, portfolio.account_type,
                  portfolio.base_currency, portfolio.holdings)
    return code, fields, sorted(portfolios)


def make_mutant(original, mutated):
    """Return create_portfolio with one piece of code replaced."""
    source = inspect.getsource(portfolio_module.create_portfolio)
    if source.count(original) != 1:
        raise AssertionError("Expected one match for: " + original)
    namespace = dict(vars(portfolio_module))
    exec(source.replace(original, mutated), namespace)
    return namespace["create_portfolio"]


def is_killed(mutant):
    """Return True if any input separates the mutant from the original."""
    return any(
        summary(mutant, count, arguments)
        != summary(portfolio_module.create_portfolio, count, arguments)
        for count, arguments in TEST_INPUTS)


class TestMutation(unittest.TestCase):
    """Runs every mutant against the test inputs."""

    def test_original_function_gives_the_expected_results(self):
        """Sanity check of three inputs on the original function."""
        original = portfolio_module.create_portfolio
        code, fields, names = summary(original, 0, TEST_INPUTS[0][1])
        self.assertEqual("OK", code)
        self.assertEqual(("Main", "GIA", "GBP", {}), fields)
        self.assertEqual(["Main"], names)
        self.assertEqual(
            "NAME_TOO_LONG", summary(original, 0, TEST_INPUTS[4][1])[0])
        self.assertEqual(
            "DUPLICATE_NAME", summary(original, 3, TEST_INPUTS[22][1])[0])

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
