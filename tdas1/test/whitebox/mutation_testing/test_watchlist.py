"""Run each mutant against the branch suite in an isolated namespace."""

import inspect
import unittest
from unittest.mock import patch

from investment_assistant.products import watchlist as run
from tdas1.test.whitebox.branch_coverage import (
    test_watchlist as suite,
)

CHANGES = [
    ('item == code', 'item != code'),
    ('code not in result', 'code in result'),
    ('action not in', 'action in'),
    ('code not in catalogue', 'code in catalogue'),
    ('item not in result', 'item in result'),
    ('action == "clear"', 'action != "clear"'),
    ('not code.strip()', 'code.strip()'),
    ('not item.strip()', 'item.strip()'),
    ('code is not None', 'code is None'),
    ('return result', 'return []'),
    ('action == "add"', 'action != "add"'),
    ('action == "remove"', 'action != "remove"'),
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
