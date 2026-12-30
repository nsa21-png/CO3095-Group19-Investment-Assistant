"""NED-06 white-box tests: mutation testing.

Tool: unittest. Each mutant is a copy of estimate_dividend_tax with one
small fault, made with the operators taught in Lecture 9. A mutant is
killed when at least one test input gives a different result from the
original.

AOR arithmetic, ROR relational and COR conditional operator replacement,
UOI unary operator insertion and SVR scalar variable replacement.

Mutation score = killed / (total - equivalent) = 20 / (22 - 2) = 100%.
Mutant 7 is equivalent: at exactly 125140 the reduced allowance is already
0. Mutant 11 is equivalent: when other income equals the allowance, the
part covered is 0 either way.
"""

import inspect
import unittest

from investment_assistant import calculators

# Number, operator, original code, mutated code.
MUTANTS = [
    (1, "ROR", "len(dividends) < 1", "len(dividends) <= 1"),
    (2, "ROR", "> MAX_DIVIDENDS", ">= MAX_DIVIDENDS"),
    (3, "COR", "< 1 or len", "< 1 and len"),
    (4, "ROR", "other_income < 0", "other_income <= 0"),
    (5, "ROR", "payment < 0", "payment <= 0"),
    (6, "AOR", "total += payment", "total -= payment"),
    (7, "ROR", "income > TAPER_END", "income >= TAPER_END"),
    (8, "ROR", "income > TAPER_START", "income < TAPER_START"),
    (9, "AOR", "PERSONAL_ALLOWANCE - (", "PERSONAL_ALLOWANCE + ("),
    (10, "AOR", "TAPER_START) // 2", "TAPER_START) * 2"),
    (11, "ROR", "other_income < allowance", "other_income <= allowance"),
    (12, "ROR", "if other_income < allowance", "if other_income > allowance"),
    (13, "AOR", "allowance - other_income)", "allowance + other_income)"),
    (14, "SVR", "total - covered), 2)", "total), 2)"),
    (15, "AOR", "total - covered - untaxed", "total - covered + untaxed"),
    (16, "AOR", "allowance) + untaxed", "allowance) - untaxed"),
    (17, "UOI", "max(0, limit - position)", "max(0, -(limit - position))"),
    (18, "ROR", "part > 0", "part >= 0"),
    (19, "AOR", "part * rate / 100", "part * rate * 100"),
    (20, "AOR", "position += part", "position -= part"),
    (21, "AOR", "left - part", "left + part"),
    (22, "SVR", "min(left, max", "min(total, max"),
]
EQUIVALENT = [7, 11]

TEST_INPUTS = [
    ([4500], 10570),
    ([2500], 0),
    ([0], 20000),
    ([2500], 49270),
    ([1000, 1500], 108000),
    ([5140], 120000),
    ([100000], 35200),
    ([100], 12570),
    ([-1], 20000),
    ([100] * 50, 20000),
    ([100] * 51, 20000),
]


def run(function, inputs):
    """Return the function's result, or the type of error it raised."""
    try:
        return function(*inputs)
    except ValueError as error:
        return type(error).__name__


def make_mutant(original, mutated):
    """Return estimate_dividend_tax with one piece of code replaced."""
    source = inspect.getsource(calculators.estimate_dividend_tax)
    if source.count(original) != 1:
        raise AssertionError(f"Expected one match for: {original}")
    namespace = dict(vars(calculators))
    exec(source.replace(original, mutated), namespace)
    return namespace["estimate_dividend_tax"]


def is_killed(mutant):
    """Return True if any input separates the mutant from the original."""
    return any(
        run(mutant, inputs)
        != run(calculators.estimate_dividend_tax, inputs)
        for inputs in TEST_INPUTS)


class TestMutation(unittest.TestCase):
    """Checks that the test inputs detect every planted fault."""

    def test_mutants_are_killed(self):
        """Expected: every mutant is killed except mutants 7 and 11."""
        for number, operator, original, mutated in MUTANTS:
            with self.subTest(mutant=number, operator=operator):
                self.assertEqual(number not in EQUIVALENT,
                                 is_killed(make_mutant(original, mutated)))

    def test_original_result_is_correct(self):
        """Expected: 500 x 10.75% + 1500 x 35.75% = 590."""
        result = calculators.estimate_dividend_tax([2500], 49270)
        self.assertEqual([(10.75, 500), (35.75, 1500)], result["taxed"])
        self.assertEqual(590, result["tax"])


if __name__ == "__main__":
    unittest.main()
