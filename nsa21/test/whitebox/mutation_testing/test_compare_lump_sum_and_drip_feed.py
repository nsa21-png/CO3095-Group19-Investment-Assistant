"""NED-09 white-box tests: mutation testing.

Tool: unittest. Each mutant is a copy of compare_lump_sum_and_drip_feed with
one small fault, made with the operators taught in Lecture 9. A mutant is
killed when at least one test input gives a different result from the
original.

AOR arithmetic, ROR relational and COR conditional operator replacement,
UOI unary operator insertion and SVR scalar variable replacement.

Mutation score = killed / (total - equivalent) = 27 / (27 - 0) = 100%.
"""

import inspect
import unittest

from investment_assistant import calculators

# Number, operator, original code, mutated code.
MUTANTS = [
    (1, "ROR", "amount <= 0", "amount < 0"),
    (2, "ROR", "months < MIN_DRIP", "months <= MIN_DRIP"),
    (3, "ROR", "months > MAX_DRIP", "months >= MAX_DRIP"),
    (4, "COR", "MONTHS or months", "MONTHS and months"),
    (5, "ROR", "annual_rate <= MIN_RATE", "annual_rate < MIN_RATE"),
    (6, "ROR", "annual_rate > MAX_RATE", "annual_rate >= MAX_RATE"),
    (7, "ROR", "cash_rate < 0", "cash_rate <= 0"),
    (8, "ROR", "cash_rate > MAX_RATE", "cash_rate >= MAX_RATE"),
    (9, "ROR", "fall < 0", "fall <= 0"),
    (10, "ROR", "fall > MAX_FALL", "fall >= MAX_FALL"),
    (11, "ROR", "fall_month < 1", "fall_month <= 1"),
    (12, "ROR", "fall_month > months", "fall_month >= months"),
    (13, "AOR", "1 + annual_rate / 100", "1 - annual_rate / 100"),
    (14, "AOR", "1 + cash_rate / 100", "1 - cash_rate / 100"),
    (15, "AOR", "months - month + 1", "months - month + 2"),
    (16, "AOR", "invested += payment", "invested -= payment"),
    (17, "AOR", "(cash - payment)", "(cash + payment)"),
    (18, "SVR", "change = monthly_growth", "change = monthly_interest"),
    (19, "ROR", "if fall > 0", "if fall >= 0"),
    (20, "COR", "fall > 0 and month", "fall > 0 or month"),
    (21, "ROR", "month == fall_month", "month != fall_month"),
    (22, "AOR", "1 - fall / 100", "1 + fall / 100"),
    (23, "SVR", "min(lump_lowest, lump_sum)", "min(lump_sum, amount)"),
    (24, "AOR", "invested + cash)", "invested - cash)"),
    (25, "UOI", "round(lump_sum - invested", "round(-lump_sum - invested"),
    (26, "ROR", "difference > 0", "difference >= 0"),
    (27, "ROR", "difference < 0", "difference <= 0"),
]

TEST_INPUTS = [
    (12000, 12, 7, 4, 20, 3),
    (12000, 12, 7, 0, 0, 1),
    (2000, 2, 0, 0, 0, 1),
    (0, 12, 7, 4, 20, 3),
    (12000, 60, 7, 4, 20, 3),
    (12000, 1, 7, 4, 20, 1),
    (12000, 12, -100, 4, 20, 3),
    (12000, 12, 100, 100, 90, 12),
]


def run(function, inputs):
    """Return the function's result, or the error message it raised."""
    try:
        return function(*inputs)
    except ValueError as error:
        return str(error)


def make_mutant(original, mutated):
    """Return the function with one piece of code replaced."""
    source = inspect.getsource(calculators.compare_lump_sum_and_drip_feed)
    if source.count(original) != 1:
        raise AssertionError(f"Expected one match for: {original}")
    namespace = dict(vars(calculators))
    exec(source.replace(original, mutated), namespace)
    return namespace["compare_lump_sum_and_drip_feed"]


def is_killed(mutant):
    """Return True if any input separates the mutant from the original."""
    return any(
        run(mutant, inputs)
        != run(calculators.compare_lump_sum_and_drip_feed, inputs)
        for inputs in TEST_INPUTS)


class TestMutation(unittest.TestCase):
    """Checks that the test inputs detect every planted fault."""

    def test_mutants_are_killed(self):
        """Expected: every mutant is killed."""
        for number, operator, original, mutated in MUTANTS:
            with self.subTest(mutant=number, operator=operator):
                self.assertTrue(is_killed(make_mutant(original, mutated)))

    def test_original_result_is_correct(self):
        """The market falls 10% after 1000 of 2000. Expected: 1900."""
        result = calculators.compare_lump_sum_and_drip_feed(
            2000, 2, 0, 0, 10, 1)
        self.assertEqual(1900, result["drip_feed"])
        self.assertEqual(1800, result["lump_sum_lowest"])


if __name__ == "__main__":
    unittest.main()
