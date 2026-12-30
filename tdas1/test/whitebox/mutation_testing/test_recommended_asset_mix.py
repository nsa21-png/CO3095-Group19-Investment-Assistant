"""Mutation testing. Tool: unittest.

Check twelve single changes against the branch tests.
"""

import unittest

from tdas1.mutations import check_mutants
from tdas1.test.whitebox.branch_coverage import (
    test_recommended_asset_mix as suite,
)

CHANGES = [
    ('is not True', 'is True'),
    ('risk_profile.strip()', 'risk_profile'),
    ('.casefold()', '.upper()'),
    ('level not in', 'level in'),
    ('contributions = [contributions]', 'contributions = []'),
    ('amount is None or', 'amount is None and'),
    ('amount == 0', 'amount < 0'),
    ('total +=', 'total ='),
    ('numerator * 100', 'numerator * 10'),
    ('value // 100', 'value // 10'),
    ('reverse=True', 'reverse=False'),
    ('pence[kind] += 1', 'pence[kind] -= 1'),
]


class TestMixMutations(unittest.TestCase):
    def test_detect_all_mix_mutants(self):
        check_mutants(self, suite, CHANGES)
