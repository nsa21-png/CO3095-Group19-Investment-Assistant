# Testing technique: Mutation testing. Tool: unittest.

import unittest

from tdas1.mutations import check_mutants
from tdas1.test.whitebox.branch_coverage import (
    test_portfolio_text_report as suite,
)


CHANGES = [
    ('"No holdings yet."', '"HOLDINGS"'),
    ('if not row["priced"]:', 'if row["priced"]:'),
    ("allocation.get(asset, 0) + value", "value"),
    ("len(report['rows'])", "len(allocation)"),
    ("report['cost']", "report['value']"),
    ("report['gain']", "abs(report['gain'])"),
    ("gain:.2f", "gain:.0f"),
    ("sorted(allocation.items())", "allocation.items()"),
    ("weight = 0.0", "weight = 100.0"),
    ('value / report["value"]', 'value / report["cost"]'),
    ("if not path.strip():", "if not path:"),
    ('suffix.lower() != ".txt"', 'suffix.lower() == ".csv"'),
    ('destination.open("x",', 'destination.open("w",'),
    ("handle.write(result)", "handle.write(result.rstrip())"),
]


class TestReportMutations(unittest.TestCase):
    def test_each_change_against_the_same_branch_tests(self):
        check_mutants(self, suite, CHANGES)
