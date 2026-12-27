"""NED-01 white-box tests: mutation testing.

Tool: unittest. Each mutant is a copy of project_growth with one small
fault, made with the operators taught in Lecture 9. A mutant is killed when
at least one test input gives a different result from the original.

AOR arithmetic, ROR relational and COR conditional operator replacement,
UOI unary operator insertion, SVR scalar variable replacement and
ABS absolute value insertion.

M16 is equivalent: the check before it already rejects a negative lump sum,
so abs(lump_sum) always equals lump_sum. It cannot be killed.

Mutation score = killed / (total - equivalent) = 15 / (16 - 1) = 100%.
"""

import inspect
import unittest

from investment_assistant import calculators

# Number, operator, original code, mutated code.
MUTANTS = [
    (1, "ROR", "if lump_sum < 0:", "if lump_sum <= 0:"),
    (2, "ROR", "if monthly_contribution < 0:",
     "if monthly_contribution <= 0:"),
    (3, "COR", "lump_sum == 0 and monthly", "lump_sum == 0 or monthly"),
    (4, "ROR", "annual_rate <= MIN_RATE", "annual_rate < MIN_RATE"),
    (5, "ROR", "annual_rate > MAX_RATE", "annual_rate >= MAX_RATE"),
    (6, "COR", "MIN_RATE or annual_rate", "MIN_RATE and annual_rate"),
    (7, "ROR", "years < 1", "years <= 1"),
    (8, "ROR", "years > MAX_YEARS", "years >= MAX_YEARS"),
    (9, "AOR", "(1 + annual_rate / 100)", "(1 - annual_rate / 100)"),
    (10, "AOR", "(balance + monthly_contribution) *",
     "(balance - monthly_contribution) *"),
    (11, "AOR", "* monthly_growth + monthly", "* monthly_growth - monthly"),
    (12, "UOI", "if pay_at_start:", "if not pay_at_start:"),
    (13, "SVR", "range(MONTHS_PER_YEAR)", "range(years)"),
    (14, "AOR", "final_value - total_paid_in", "final_value + total_paid_in"),
    (15, "ROR", "if growth > 0:", "if growth >= 0:"),
    (16, "ABS", "balance = lump_sum", "balance = abs(lump_sum)"),
]
EQUIVALENT = {16}

TEST_INPUTS = [
    (1000, 100, 5, 2, False),
    (1000, 100, 5, 2, True),
    (0, 100, 5, 1, False),
    (1000, 0, 5, 1, False),
    (0, 0, 5, 1, False),
    (1000, 100, -100, 1, False),
    (1000, 100, 100, 1, False),
    (1000, 100, 101, 1, False),
    (1000, 100, 0, 1, False),
    (1000, 100, 5, 60, False),
]


def run(function, inputs):
    """Return the function's result, or the type of error it raised."""
    try:
        return function(*inputs)
    except (ValueError, ZeroDivisionError, TypeError) as error:
        return type(error).__name__


def make_mutant(original, mutated):
    """Return project_growth with one piece of code replaced."""
    source = inspect.getsource(calculators.project_growth)
    if source.count(original) != 1:
        raise AssertionError(f"Expected one match for: {original}")
    namespace = dict(vars(calculators))
    exec(source.replace(original, mutated), namespace)
    return namespace["project_growth"]


def is_killed(mutant):
    """Return True if any input separates the mutant from the original."""
    return any(run(mutant, inputs) != run(calculators.project_growth, inputs)
               for inputs in TEST_INPUTS)


class TestMutation(unittest.TestCase):
    """Checks that the test inputs detect every planted fault."""

    def test_non_equivalent_mutants_are_killed(self):
        """Expected: mutants 1 to 15 are all killed."""
        for number, operator, original, mutated in MUTANTS:
            if number not in EQUIVALENT:
                with self.subTest(mutant=number, operator=operator):
                    self.assertTrue(is_killed(make_mutant(original, mutated)))

    def test_equivalent_mutant_survives(self):
        """Expected: mutant 16 behaves the same as the original."""
        _, _, original, mutated = MUTANTS[-1]
        self.assertFalse(is_killed(make_mutant(original, mutated)))

    def test_original_results_are_correct(self):
        """Expected: the original gives 3618.38 for the first input."""
        result = calculators.project_growth(*TEST_INPUTS[0])
        self.assertAlmostEqual(3618.38, result["final_value"], places=2)


if __name__ == "__main__":
    unittest.main()
