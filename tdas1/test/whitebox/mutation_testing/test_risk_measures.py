"""Mutation testing. Tool: unittest.

Check the guards, returns, peaks, loss count and summary statistics.
"""

import unittest

from tdas1.mutations import check_mutants
from tdas1.test.whitebox.branch_coverage import test_risk_measures as suite

CHANGES = [
    ("len(values) < 2", "len(values) <= 2"),
    ("previous is None or", "previous is None and"),
    ("if previous == 0:", "if previous != 0:"),
    ("if current is None:", "if current is not None:"),
    ("values[1:]", "values[2:]"),
    ("current - previous", "previous - current"),
    ("change < 0", "change <= 0"),
    ("losses += 1", "losses = 1"),
    ("current > peak", "current < peak"),
    ("drop > max_drop", "drop < max_drop"),
    ("pstdev(returns)", "sum(returns)"),
    ("rate * 100", "rate * 10"),
    ("min(returns)", "max(returns)"),
]


class TestRiskMutations(unittest.TestCase):
    def test_changed_measurements(self):
        check_mutants(self, suite, CHANGES)
