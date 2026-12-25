"""Run each mutant against the branch suite in an isolated namespace."""

import inspect
import unittest
from unittest.mock import patch

from investment_assistant.products import catalogue_search as run
from tdas1.test.whitebox.branch_coverage import (
    test_catalogue_search as suite,
)

CHANGES = [
    ('price < low', 'price <= low'),
    ('price > high', 'price >= high'),
    ('high < low', 'high <= low'),
    ('text not in code.casefold()', 'text in code.casefold()'),
    ('text not in name', 'text in name'),
    ('product["kind"] != kind', 'product["kind"] == kind'),
    ('kind not in', 'kind in'),
    ('low is None', 'low is not None'),
    ('price is None', 'price is not None'),
    ('return matches', 'return {}'),
    ('query.strip().casefold()', 'query.strip()'),
    ('high is None or', 'high is None and'),
]


class TestMutations(unittest.TestCase):
    def test_baseline_and_mutants(self):
        source = inspect.getsource(run)
        baseline = unittest.defaultTestLoader.loadTestsFromModule(suite)
        result = unittest.TestResult()
        baseline.run(result)
        self.assertTrue(result.wasSuccessful())
        self.assertGreater(result.testsRun, 0)
        for old, new in CHANGES:
            with self.subTest(change=(old, new)):
                self.assertEqual(source.count(old), 1)
                env = run.__globals__.copy()
                exec(source.replace(old, new), env)
                tests = unittest.defaultTestLoader.loadTestsFromModule(suite)
                with patch.object(suite, "run", env[run.__name__]):
                    outcome = unittest.TestResult()
                    tests.run(outcome)
                self.assertTrue(outcome.failures or outcome.errors, old)
