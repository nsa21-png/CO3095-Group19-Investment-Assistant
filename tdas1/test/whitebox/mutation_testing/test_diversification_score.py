"""Mutation testing. Tool: unittest.

Change one expression at a time and run the unchanged branch tests.
"""

import unittest

from tdas1.mutations import check_mutants
from tdas1.test.whitebox.branch_coverage import (
    test_diversification_score as suite,
)

CHANGES = [
    ("if not holdings:", "if holdings:"),
    ("if not isinstance(row, dict):", "if isinstance(row, dict):"),
    ("symbol.strip().upper()", "symbol.strip()"),
    ("if not SYMBOL_PATTERN", "if SYMBOL_PATTERN"),
    ("if amount is None:", "if amount is not None:"),
    ("if amount == 0:", "if amount != 0:"),
    ("numerator * 100", "numerator * 10"),
    ("totals.get(symbol, 0) + units", "units"),
    ("if not totals:", "if totals:"),
    ("max(totals,", "min(totals,"),
    ("value * value", "value + value"),
    ("1 - Fraction", "1 + Fraction"),
    ("100 * share", "10 * share"),
    ("] > total", "] >= total"),
]


class TestScoreMutations(unittest.TestCase):
    def test_single_changes(self):
        check_mutants(self, suite, CHANGES)
