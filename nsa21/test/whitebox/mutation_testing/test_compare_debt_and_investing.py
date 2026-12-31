"""NED-08 white-box tests: mutation testing.

Tool: unittest. Each mutant is a copy of compare_debt_and_investing with
one small fault, made with the operators taught in Lecture 9. A mutant is
killed when at least one test input gives a different result from the
original.

AOR arithmetic, ROR relational and COR conditional operator replacement,
UOI unary operator insertion and SVR scalar variable replacement.

Mutation score = killed / (total - equivalent) = 24 / (24 - 0) = 100%.
"""

import inspect
import unittest

from investment_assistant import calculators

# Number, operator, original code, mutated code.
MUTANTS = [
    (1, "ROR", "debt <= 0", "debt < 0"),
    (2, "ROR", "spare <= 0", "spare < 0"),
    (3, "ROR", "payment < 0", "payment <= 0"),
    (4, "COR", "debt <= 0 or", "debt <= 0 and"),
    (5, "ROR", "debt_rate < 0", "debt_rate <= 0"),
    (6, "ROR", "debt_rate > MAX_RATE", "debt_rate >= MAX_RATE"),
    (7, "ROR", "growth_rate <= MIN_RATE", "growth_rate < MIN_RATE"),
    (8, "ROR", "growth_rate > MAX_RATE", "growth_rate >= MAX_RATE"),
    (9, "ROR", "years < 1", "years <= 1"),
    (10, "ROR", "years > MAX_YEARS", "years >= MAX_YEARS"),
    (11, "AOR", "1 + debt_rate / 100", "1 - debt_rate / 100"),
    (12, "AOR", "1 + growth_rate / 100", "1 - growth_rate / 100"),
    (13, "SVR", "(spare, 0)", "(0, spare)"),
    (14, "AOR", "PER_YEAR + 1)", "PER_YEAR - 1)"),
    (15, "AOR", "owed * monthly_interest", "owed + monthly_interest"),
    (16, "AOR", "payment + extra", "payment - extra"),
    (17, "AOR", "owed - paid", "owed + paid"),
    (18, "SVR", "invested * monthly_growth", "invested * monthly_interest"),
    (19, "AOR", "spare - paid", "spare + paid"),
    (20, "ROR", "owed == 0", "owed != 0"),
    (21, "UOI", "and cleared_month is None", "and not cleared_month is None"),
    (22, "AOR", "invested - owed", "invested + owed"),
    (23, "ROR", "difference >= SMALL", "difference > SMALL"),
    (24, "ROR", "difference <= -SMALL", "difference < -SMALL"),
]

TEST_INPUTS = [
    (1000, 20, 100, 100, 5, 1),
    (3000, 5, 100, 100, 10, 1),
    (0, 5, 100, 100, 5, 1),
    (1000, 5, 100, 0, 5, 1),
    (1000, 0, 0, 100, 0, 1),
    (1000, 100, 100, 100, 100, 1),
    (1000, 5, 100, 100, -100, 1),
    (1000, 5, 100, 100, 5, 60),
    (1000, 10, 0, 1.81, 0, 1),
    (1000, 0, 0, 1.85, 10, 1),
]


def run(function, inputs):
    """Return the function's result, or the error message it raised."""
    try:
        return function(*inputs)
    except ValueError as error:
        return str(error)


def make_mutant(original, mutated):
    """Return compare_debt_and_investing with one piece of code replaced."""
    source = inspect.getsource(calculators.compare_debt_and_investing)
    if source.count(original) != 1:
        raise AssertionError(f"Expected one match for: {original}")
    namespace = dict(vars(calculators))
    exec(source.replace(original, mutated), namespace)
    return namespace["compare_debt_and_investing"]


def is_killed(mutant):
    """Return True if any input separates the mutant from the original."""
    return any(
        run(mutant, inputs)
        != run(calculators.compare_debt_and_investing, inputs)
        for inputs in TEST_INPUTS)


class TestMutation(unittest.TestCase):
    """Checks that the test inputs detect every planted fault."""

    def test_mutants_are_killed(self):
        """Expected: every mutant is killed."""
        for number, operator, original, mutated in MUTANTS:
            with self.subTest(mutant=number, operator=operator):
                self.assertTrue(is_killed(make_mutant(original, mutated)))

    def test_original_result_is_correct(self):
        """2400 paid in, less the debt of 1000. Expected: 1400 left."""
        result = calculators.compare_debt_and_investing(
            1000, 0, 100, 100, 0, 1)
        self.assertEqual(1400, result["debt_first"])
        self.assertEqual(5, result["debt_first_cleared"])


if __name__ == "__main__":
    unittest.main()
