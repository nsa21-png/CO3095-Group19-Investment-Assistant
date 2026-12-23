"""NED-02 white-box tests: mutation testing.

Tool: unittest. Each mutant is a copy of fee_impact with one small fault,
made with the operators taught in Lecture 9. A mutant is killed when at
least one test input gives a different result from the original.

AOR arithmetic, ROR relational and COR conditional operator replacement,
UOI unary operator insertion, SVR scalar variable replacement and
ABS absolute value (here, removing it).

Mutation score = killed / (total - equivalent) = 17 / (17 - 0) = 100%.
"""

import inspect
import unittest

from investment_assistant import calculators

# Number, operator, original code, mutated code.
MUTANTS = [
    (1, "ROR", "annual_fee < 0", "annual_fee <= 0"),
    (2, "ROR", "annual_fee > MAX_FEE", "annual_fee >= MAX_FEE"),
    (3, "COR", "annual_fee < 0 or", "annual_fee < 0 and"),
    (4, "ROR", "other_fee < 0", "other_fee <= 0"),
    (5, "ROR", "other_fee > MAX_FEE", "other_fee >= MAX_FEE"),
    (6, "UOI", "(annual_rate, annual_fee)", "(annual_rate, -annual_fee)"),
    (7, "SVR", "(annual_rate, other_fee)", "(annual_rate, annual_fee)"),
    (8, "AOR", '- current["yearly', '+ current["yearly'),
    (9, "SVR", "yearly_costs[-1]", "yearly_costs[0]"),
    (10, "ROR", 'no_fee["final_value"] > 0', 'no_fee["final_value"] >= 0'),
    (11, "AOR", '["final_value"] * 100', '["final_value"] / 100'),
    (12, "ROR", "cost_percent == 0", "cost_percent != 0"),
    (13, "ROR", "< LOW_IMPACT", "<= LOW_IMPACT"),
    (14, "ROR", "< HIGH_IMPACT", "> HIGH_IMPACT"),
    (15, "ROR", "annual_fee < other_fee", "annual_fee <= other_fee"),
    (16, "ROR", "annual_fee > other_fee", "annual_fee >= other_fee"),
    (17, "ABS", "abs(current", "(current"),
]

TEST_INPUTS = [
    (1000, 100, 5, 10, 1.5, 0.5),
    (1000, 100, 5, 10, 0.5, 1.5),
    (1000, 0, 5, 2, 1, 1),
    (1000, 0, 5, 1, 0, 1),
    (1000, 0, 5, 1, 1, 0),
    (1000, 0, 5, 1, 10, 1),
    (1000, 0, 5, 1, 1, 10),
    (1000, 0, 5, 1, -1, 1),
    (10000, 0, 5, 1, 5, 0),
    (1000, 0, 5, 20, 1, 0),
    (1, 0, -99.99, 60, 1, 0),
]


def run(function, inputs):
    """Return the function's result, or the type of error it raised."""
    try:
        return function(*inputs)
    except (ValueError, ZeroDivisionError, TypeError) as error:
        return type(error).__name__


def make_mutant(original, mutated):
    """Return fee_impact with one piece of code replaced."""
    source = inspect.getsource(calculators.fee_impact)
    if source.count(original) != 1:
        raise AssertionError(f"Expected one match for: {original}")
    namespace = dict(vars(calculators))
    exec(source.replace(original, mutated), namespace)
    return namespace["fee_impact"]


def is_killed(mutant):
    """Return True if any input separates the mutant from the original."""
    return any(run(mutant, inputs) != run(calculators.fee_impact, inputs)
               for inputs in TEST_INPUTS)


class TestMutation(unittest.TestCase):
    """Checks that the test inputs detect every planted fault."""

    def test_mutants_are_killed(self):
        """Expected: mutants 1 to 17 are all killed."""
        for number, operator, original, mutated in MUTANTS:
            with self.subTest(mutant=number, operator=operator):
                self.assertTrue(is_killed(make_mutant(original, mutated)))

    def test_original_results_are_correct(self):
        """Expected: the original gives a cost of 1416.94."""
        result = calculators.fee_impact(*TEST_INPUTS[0])
        self.assertAlmostEqual(1416.94, result["fee_cost"], places=2)


if __name__ == "__main__":
    unittest.main()
