"""NED-05 white-box tests: mutation testing.

Tool: unittest. Each mutant is a copy of estimate_capital_gains_tax with
one small fault, made with the operators taught in Lecture 9. A mutant is
killed when at least one test input gives a different result from the
original.

AOR arithmetic, ROR relational and COR conditional operator replacement,
UOI unary operator insertion and SVR scalar variable replacement.

Mutation score = killed / (total - equivalent) = 19 / (20 - 1) = 100%.
Mutant 7 is equivalent: when both amounts are the same, adding 0 to the
gains or to the losses changes nothing.
"""

import inspect
import unittest

from investment_assistant import calculators

# Number, operator, original code, mutated code.
MUTANTS = [
    (1, "ROR", "len(sales) < 1", "len(sales) <= 1"),
    (2, "ROR", "> MAX_SALES", ">= MAX_SALES"),
    (3, "ROR", "taxable_income < 0", "taxable_income <= 0"),
    (4, "ROR", "received < 0", "received <= 0"),
    (5, "ROR", "paid < 0", "paid <= 0"),
    (6, "COR", "received < 0 or", "received < 0 and"),
    (7, "ROR", "received > paid", "received >= paid"),
    (8, "ROR", "received > paid", "received < paid"),
    (9, "AOR", "gains += received - paid", "gains += received + paid"),
    (10, "AOR", "losses += paid - received", "losses += paid + received"),
    (11, "AOR", "gains - losses", "gains + losses"),
    (12, "AOR", "net_gain - CGT_ALLOWANCE", "net_gain + CGT_ALLOWANCE"),
    (13, "AOR", "BASIC_RATE_BAND - taxable_income",
     "BASIC_RATE_BAND + taxable_income"),
    (14, "SVR", "min(taxable_gain, band_left)", "min(net_gain, band_left)"),
    (15, "ROR", "net_gain <= 0", "net_gain < 0"),
    (16, "ROR", "taxable_gain == 0", "taxable_gain != 0"),
    (17, "ROR", "higher_part == 0", "higher_part >= 0"),
    (18, "SVR", "higher_part * CGT_HIGHER_RATE",
     "higher_part * CGT_BASIC_RATE"),
    (19, "AOR", "* CGT_BASIC_RATE\n", "/ CGT_BASIC_RATE\n"),
    (20, "UOI", "max(0, net_gain))", "max(0, -net_gain))"),
]
EQUIVALENT = [7]

SALE = (5000, 1000)
TEST_INPUTS = [
    ([SALE], 0),
    ([SALE, (1000, 1500)], 20000),
    ([SALE], 37200),
    ([SALE], 50000),
    ([(2000, 1000)], 20000),
    ([(1000, 1000)], 20000),
    ([(0, 1000)], 20000),
    ([(1000, 0)], 20000),
    ([(-1, 1000)], 20000),
    ([SALE] * 20, 20000),
]


def run(function, inputs):
    """Return the function's result, or the type of error it raised."""
    try:
        return function(*inputs)
    except ValueError as error:
        return type(error).__name__


def make_mutant(original, mutated):
    """Return estimate_capital_gains_tax with one piece of code replaced."""
    source = inspect.getsource(calculators.estimate_capital_gains_tax)
    if source.count(original) != 1:
        raise AssertionError(f"Expected one match for: {original}")
    namespace = dict(vars(calculators))
    exec(source.replace(original, mutated), namespace)
    return namespace["estimate_capital_gains_tax"]


def is_killed(mutant):
    """Return True if any input separates the mutant from the original."""
    return any(
        run(mutant, inputs)
        != run(calculators.estimate_capital_gains_tax, inputs)
        for inputs in TEST_INPUTS)


class TestMutation(unittest.TestCase):
    """Checks that the test inputs detect every planted fault."""

    def test_mutants_are_killed(self):
        """Expected: every mutant is killed except equivalent mutant 7."""
        for number, operator, original, mutated in MUTANTS:
            with self.subTest(mutant=number, operator=operator):
                self.assertEqual(number not in EQUIVALENT,
                                 is_killed(make_mutant(original, mutated)))

    def test_original_results_are_correct(self):
        """Expected: 1000 to tax, with 500 at 18% and 500 at 24% = 210."""
        result = calculators.estimate_capital_gains_tax([SALE], 37200)
        self.assertEqual(500, result["basic_part"])
        self.assertEqual(500, result["higher_part"])
        self.assertEqual(210, result["tax"])


if __name__ == "__main__":
    unittest.main()
