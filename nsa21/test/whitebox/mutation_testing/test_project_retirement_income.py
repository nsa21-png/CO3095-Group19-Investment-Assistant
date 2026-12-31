"""NED-07 white-box tests: mutation testing.

Tool: unittest. Each mutant is a copy of project_retirement_income with one
small fault, made with the operators taught in Lecture 9. A mutant is
killed when at least one test input gives a different result from the
original.

AOR arithmetic, ROR relational and COR conditional operator replacement,
UOI unary operator insertion and SVR scalar variable replacement.

Mutation score = killed / (total - equivalent) = 22 / (22 - 0) = 100%.
"""

import inspect
import unittest

from investment_assistant import calculators

# Number, operator, original code, mutated code.
MUTANTS = [
    (1, "ROR", "age < MIN_AGE", "age <= MIN_AGE"),
    (2, "ROR", "age >= retirement_age", "age > retirement_age"),
    (3, "COR", "MIN_AGE or age", "MIN_AGE and age"),
    (4, "ROR", "> MAX_RETIREMENT_AGE", ">= MAX_RETIREMENT_AGE"),
    (5, "ROR", "target_income <= 0", "target_income < 0"),
    (6, "ROR", "state_pension < 0", "state_pension <= 0"),
    (7, "COR", "0 or state_pension", "0 and state_pension"),
    (8, "AOR", "retirement_age - age)", "retirement_age + age)"),
    (9, "SVR", "left = pot", "left = savings"),
    (10, "ROR", "year_age >= STATE", "year_age > STATE"),
    (11, "SVR", "pension = state_pension", "pension = target_income"),
    (12, "AOR", "target_income - pension", "target_income + pension"),
    (13, "ROR", "left < drawn", "left <= drawn"),
    (14, "ROR", "if left < drawn", "if left > drawn"),
    (15, "SVR", "drawn = left", "drawn = pot"),
    (16, "UOI", "if short_from is None", "if not short_from is None"),
    (17, "SVR", "short_from = year_age", "short_from = retirement_age"),
    (18, "AOR", "pension + drawn", "pension - drawn"),
    (19, "AOR", "left - drawn", "left + drawn"),
    (20, "AOR", "1 + annual_rate / 100", "1 - annual_rate / 100"),
    (21, "AOR", "annual_rate / 100", "annual_rate * 100"),
    (22, "SVR", "max(0, target_income", "max(1, target_income"),
]

TEST_INPUTS = [
    (18, 67, 1000, 10, 2, 20000, 12000),
    (67, 67, 1000, 0, 0, 20000, 12000),
    (17, 67, 1000, 0, 0, 20000, 12000),
    (74, 75, 25000, 0, 0, 22000, 12000),
    (74, 75, 15000, 0, 0, 1000, 0),
    (74, 76, 15000, 0, 0, 1000, 0),
    (74, 75, 15000, 0, 0, 0, 0),
    (74, 75, 15000, 0, 0, 1000, -1),
    (66, 67, 15000, 0, 0, 1000, 5000),
    (64, 65, 50000, 0, 5, 20000, 12000),
]


def run(function, inputs):
    """Return the function's result, or the error message it raised."""
    try:
        return function(*inputs)
    except ValueError as error:
        return str(error)


def make_mutant(original, mutated):
    """Return project_retirement_income with one piece of code replaced."""
    source = inspect.getsource(calculators.project_retirement_income)
    if source.count(original) != 1:
        raise AssertionError(f"Expected one match for: {original}")
    namespace = dict(vars(calculators))
    exec(source.replace(original, mutated), namespace)
    return namespace["project_retirement_income"]


def is_killed(mutant):
    """Return True if any input separates the mutant from the original."""
    return any(
        run(mutant, inputs)
        != run(calculators.project_retirement_income, inputs)
        for inputs in TEST_INPUTS)


class TestMutation(unittest.TestCase):
    """Checks that the test inputs detect every planted fault."""

    def test_mutants_are_killed(self):
        """Expected: every mutant is killed."""
        for number, operator, original, mutated in MUTANTS:
            with self.subTest(mutant=number, operator=operator):
                self.assertTrue(is_killed(make_mutant(original, mutated)))

    def test_original_result_is_correct(self):
        """25000 pays 10000 a year. Expected: 5000 for the third year."""
        result = calculators.project_retirement_income(
            74, 75, 25000, 0, 0, 22000, 12000)
        self.assertEqual([(75, 22000), (76, 22000), (77, 17000), (78, 12000)],
                         result["incomes"][:4])


if __name__ == "__main__":
    unittest.main()
