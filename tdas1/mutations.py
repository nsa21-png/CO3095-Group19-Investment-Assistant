"""Apply each single source change in memory and run the same test oracle."""

import inspect
import unittest
from unittest.mock import patch


def check_mutants(test, suite, changes):
    """Check an unmodified baseline first. Never edit products.py."""
    def evaluate(candidate):
        tests = unittest.defaultTestLoader.loadTestsFromModule(suite)
        outcome = unittest.TestResult()
        with patch.object(suite, "run", candidate):
            tests.run(outcome)
        return outcome

    original = suite.run
    baseline = evaluate(original)
    test.assertTrue(baseline.wasSuccessful(), baseline.errors)
    test.assertGreater(baseline.testsRun, 0)
    source = inspect.getsource(original)
    for old, new in changes:
        with test.subTest(change=(old, new)):
            test.assertEqual(source.count(old), 1)
            namespace = original.__globals__.copy()
            exec(source.replace(old, new), namespace)
            outcome = evaluate(namespace[original.__name__])
            test.assertEqual(outcome.testsRun, baseline.testsRun)
            test.assertFalse(outcome.wasSuccessful(), f"Survived: {old}")
