"""NED-03 white-box tests: mutation testing.

Tool: unittest. Each mutant is a copy of calculate_returns with one small
fault, made with the operators taught in Lecture 9. A mutant is killed when
at least one test input gives a different result from the original.

AOR arithmetic, ROR relational and COR conditional operator replacement,
SVR scalar variable replacement and ABS absolute value insertion.

M18 is equivalent: the loop has already rejected negative values, so abs()
never changes the last value. It cannot be killed.

Mutation score = killed / (total - equivalent) = 17 / (18 - 1) = 100%.
"""

import inspect
import unittest

from investment_assistant import calculators

# Number, operator, original code, mutated code.
MUTANTS = [
    (1, "ROR", "amount_invested <= 0", "amount_invested < 0"),
    (2, "ROR", "years < 1", "years <= 1"),
    (3, "ROR", "years > MAX_YEARS", "years >= MAX_YEARS"),
    (4, "COR", "years < 1 or", "years < 1 and"),
    (5, "ROR", "inflation_rate <= MIN_RATE", "inflation_rate < MIN_RATE"),
    (6, "ROR", "inflation_rate > MAX_RATE", "inflation_rate >= MAX_RATE"),
    (7, "ROR", "value < 0", "value <= 0"),
    (8, "ROR", "previous > 0", "previous >= 0"),
    (9, "AOR", "value / previous - 1", "value / previous + 1"),
    (10, "SVR", "previous = value", "previous = amount_invested"),
    (11, "SVR", "yearly_values[-1]", "yearly_values[0]"),
    (12, "AOR", "** (1 / years)", "** (1 * years)"),
    (13, "AOR", "1 + inflation_rate", "1 - inflation_rate"),
    (14, "AOR", "annual_growth / price", "annual_growth * price"),
    (15, "ROR", "real_annualised > 0", "real_annualised >= 0"),
    (16, "ROR", "real_annualised < 0", "real_annualised <= 0"),
    (17, "AOR", "price_growth ** years", "price_growth * years"),
    (18, "ABS", "yearly_values[-1]", "abs(yearly_values[-1])"),
]
EQUIVALENT = {18}

TEST_INPUTS = [
    (1000, [1100, 1050, 1331], 3),
    (1000, [1050], 3),
    (0, [1050], 3),
    (1000, [], 3),
    (1000, [1050] * 60, 3),
    (1000, [1050], -100),
    (1000, [1050], 100),
    (1000, [0, 500], 3),
    (1000, [1000], 0),
    (1000, [900], 3),
]


def run(function, inputs):
    """Return the function's result, or the type of error it raised."""
    try:
        return function(*inputs)
    except (ValueError, ZeroDivisionError, IndexError) as error:
        return type(error).__name__


def make_mutant(original, mutated):
    """Return calculate_returns with one piece of code replaced."""
    source = inspect.getsource(calculators.calculate_returns)
    if source.count(original) != 1:
        raise AssertionError(f"Expected one match for: {original}")
    namespace = dict(vars(calculators))
    exec(source.replace(original, mutated), namespace)
    return namespace["calculate_returns"]


def is_killed(mutant):
    """Return True if any input separates the mutant from the original."""
    original = calculators.calculate_returns
    return any(run(mutant, inputs) != run(original, inputs)
               for inputs in TEST_INPUTS)


class TestMutation(unittest.TestCase):
    """Checks that the test inputs detect every planted fault."""

    def test_non_equivalent_mutants_are_killed(self):
        """Expected: mutants 1 to 17 are all killed."""
        for number, operator, original, mutated in MUTANTS:
            if number not in EQUIVALENT:
                with self.subTest(mutant=number, operator=operator):
                    self.assertTrue(is_killed(make_mutant(original, mutated)))

    def test_equivalent_mutant_survives(self):
        """Expected: mutant 18 behaves the same as the original."""
        _, _, original, mutated = MUTANTS[-1]
        self.assertFalse(is_killed(make_mutant(original, mutated)))

    def test_original_results_are_correct(self):
        """Expected: the original gives 33.1% for the first input."""
        result = calculators.calculate_returns(*TEST_INPUTS[0])
        self.assertAlmostEqual(33.10, result["total_return"], places=2)


if __name__ == "__main__":
    unittest.main()
