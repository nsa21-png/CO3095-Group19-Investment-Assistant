"""NED-04 white-box tests: mutation testing.

Tool: unittest. Each mutant is a copy of compare_platform_costs with one
small fault, made with the operators taught in Lecture 9. A mutant is
killed when at least one test input gives a different result from the
original.

AOR arithmetic, ROR relational and COR conditional operator replacement,
UOI unary operator insertion and SVR scalar variable replacement.

Mutation score = killed / (total - equivalent) = 18 / (19 - 1) = 100%.
Mutant 10 is equivalent: when the fee equals its cap, replacing the fee
with the cap changes nothing.
"""

import inspect
import unittest

from investment_assistant import calculators

# Number, operator, original code, mutated code.
MUTANTS = [
    (1, "ROR", "balance <= 0", "balance < 0"),
    (2, "ROR", "trades < 0", "trades <= 0"),
    (3, "ROR", "< MIN_PLATFORMS", "<= MIN_PLATFORMS"),
    (4, "ROR", "> MAX_PLATFORMS", ">= MAX_PLATFORMS"),
    (5, "COR", "MIN_PLATFORMS or", "MIN_PLATFORMS and"),
    (6, "ROR", "fee_cap) < 0", "fee_cap) <= 0"),
    (7, "ROR", "percent_fee > MAX_FEE", "percent_fee >= MAX_FEE"),
    (8, "AOR", "balance * percent_fee", "balance + percent_fee"),
    (9, "COR", "fee_cap > 0 and", "fee_cap > 0 or"),
    (10, "ROR", "holding_cost > fee_cap", "holding_cost >= fee_cap"),
    (11, "ROR", "if fee_cap > 0", "if fee_cap >= 0"),
    (12, "AOR", "holding_cost + flat_fee", "holding_cost - flat_fee"),
    (13, "AOR", "trade_fee * trades", "trade_fee / trades"),
    (14, "SVR", "holding_cost = fee_cap", "holding_cost = flat_fee"),
    (15, "UOI", "key=lambda platform: platform[1]",
     "key=lambda platform: -platform[1]"),
    (16, "SVR", "costs[-1][1] -", "costs[1][1] -"),
    (17, "ROR", "saving == 0", "saving != 0"),
    (18, "ROR", "costs[0][1] == costs[1][1]",
     "costs[0][1] != costs[1][1]"),
    (19, "SVR", '"cheapest": costs[0][0]', '"cheapest": costs[-1][0]'),
]
EQUIVALENT = [10]

ALPHA = ("Alpha", 0.25, 0, 5, 0)
BETA = ("Beta", 0.45, 3, 1.5, 45)
GAMMA = ("Gamma", 0, 120, 0, 0)
TEST_INPUTS = [
    (20000, 12, [ALPHA, BETA, GAMMA]),
    (20000, 0, [ALPHA, GAMMA]),
    (20000, 12, [ALPHA, ALPHA, GAMMA]),
    (20000, 12, [ALPHA, ALPHA]),
    (20000, 12, [ALPHA] * 9 + [GAMMA]),
    (20000, 12, [ALPHA]),
    (20000, 12, [ALPHA, ("Max", 10, 0, 0, 0)]),
    (20000, 12, [ALPHA, ("Under", 0.45, 0, 0, 200)]),
    (20000, 12, [ALPHA, ("At cap", 0.45, 0, 0, 90)]),
    (0, 12, [ALPHA, GAMMA]),
]


def run(function, inputs):
    """Return the function's result, or the type of error it raised."""
    try:
        return function(*inputs)
    except (ValueError, ZeroDivisionError, IndexError) as error:
        return type(error).__name__


def make_mutant(original, mutated):
    """Return compare_platform_costs with one piece of code replaced."""
    source = inspect.getsource(calculators.compare_platform_costs)
    if source.count(original) != 1:
        raise AssertionError(f"Expected one match for: {original}")
    namespace = dict(vars(calculators))
    exec(source.replace(original, mutated), namespace)
    return namespace["compare_platform_costs"]


def is_killed(mutant):
    """Return True if any input separates the mutant from the original."""
    return any(
        run(mutant, inputs) != run(calculators.compare_platform_costs, inputs)
        for inputs in TEST_INPUTS)


class TestMutation(unittest.TestCase):
    """Checks that the test inputs detect every planted fault."""

    def test_mutants_are_killed(self):
        """Expected: every mutant is killed except equivalent mutant 10."""
        for number, operator, original, mutated in MUTANTS:
            with self.subTest(mutant=number, operator=operator):
                self.assertEqual(number not in EQUIVALENT,
                                 is_killed(make_mutant(original, mutated)))

    def test_original_results_are_correct(self):
        """Expected: Beta costs 45 + 3 + 12 x 1.50 = 66, saving 54."""
        result = calculators.compare_platform_costs(*TEST_INPUTS[0])
        self.assertEqual(("Beta", 66), result["costs"][0])
        self.assertEqual(54, result["saving"])


if __name__ == "__main__":
    unittest.main()
