"""RHEMA-01 create_profile: branch coverage.

Together the tests take every decision in the function both ways, true and
false.

Tool: unittest.
"""

import unittest
from investment_assistant.profiles import create_profile


class TestBranchCoverage(unittest.TestCase):

    def test_valid_profile(self):
        profile = create_profile("Alex", 25, 30000, 1000, 5000, "beginner")
        self.assertEqual(profile.name, "Alex")

    def test_blank_name(self):
        with self.assertRaises(ValueError):
            create_profile("   ", 25, 30000, 1000, 5000, "beginner")

    def test_name_too_long(self):
        with self.assertRaises(ValueError):
            create_profile("A" * 51, 25, 30000, 1000, 5000, "beginner")

    def test_age_as_text(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", "25", 30000, 1000, 5000, "beginner")

    def test_underage(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 16, 30000, 1000, 5000, "beginner")

    def test_overage(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 125, 30000, 1000, 5000, "beginner")

    def test_invalid_income(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, "invalid", 1000, 5000, "beginner")

    def test_infinite_savings(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, 1000, float("inf"), "beginner")

    def test_negative_expenses(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, -100, 5000, "beginner")

    def test_experience_as_number(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, 1000, 5000, 10)

    def test_unknown_experience(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, 1000, 5000, "unknown")


if __name__ == "__main__":
    unittest.main()
