"""NED-09 white-box tests: statement coverage.

Tools: unittest and coverage.py. The tests run every statement of
compare_lump_sum_and_drip_feed at least once.
"""

import unittest

from investment_assistant.calculators import compare_lump_sum_and_drip_feed


class TestStatementCoverage(unittest.TestCase):
    """The smallest set of tests that runs every statement."""

    def test_error_statements(self):
        """Runs the six raise statements. Expected: their messages."""
        cases = [((0, 2, 0, 0, 0, 1), "Amount to invest"),
                 ((2000, 1, 0, 0, 0, 1), "Months must"),
                 ((2000, 2, -100, 0, 0, 1), "Annual rate"),
                 ((2000, 2, 0, -1, 0, 1), "Cash interest"),
                 ((2000, 2, 0, 0, 91, 1), "Market fall"),
                 ((2000, 2, 0, 0, 0, 3), "The fall must")]
        for inputs, message in cases:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    compare_lump_sum_and_drip_feed(*inputs)

    def test_each_option_ahead(self):
        """2 payments of 1000. The market falls 10% in month 1.

        Expected: 2000 x 0.9 = 1800, and 900 + 1000 = 1900. With growth
        and no fall the lump sum is ahead, and with neither they match.
        """
        result = compare_lump_sum_and_drip_feed(2000, 2, 0, 0, 10, 1)
        self.assertEqual(1800, result["lump_sum"])
        self.assertEqual(1900, result["drip_feed"])
        self.assertEqual("drip-feeding", result["ahead"])
        for growth, ahead in [(10, "lump sum"), (0, "same")]:
            with self.subTest(ahead=ahead):
                result = compare_lump_sum_and_drip_feed(
                    2000, 2, growth, 0, 0, 1)
                self.assertEqual(ahead, result["ahead"])


if __name__ == "__main__":
    unittest.main()
