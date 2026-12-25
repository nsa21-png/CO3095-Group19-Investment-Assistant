"""RHEMA-01 create_profile: statement coverage.

Together the tests run every statement of the function at least once.

Tool: unittest.
"""

import unittest
from investment_assistant.profiles import create_profile


class TestStatementCoverage(unittest.TestCase):

    def test_valid_profile(self):
        profile = create_profile("Alex", 25, 30000, 1000, 5000, "beginner")
        self.assertEqual(profile.name, "Alex")
        self.assertEqual(profile.age, 25)

    def test_empty_name(self):
        with self.assertRaises(ValueError):
            create_profile("", 25, 30000, 1000, 5000, "beginner")

    def test_long_name(self):
        with self.assertRaises(ValueError):
            create_profile("A" * 51, 25, 30000, 1000, 5000, "beginner")

    def test_invalid_age_type(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25.5, 30000, 1000, 5000, "beginner")

    def test_invalid_age(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 121, 30000, 1000, 5000, "beginner")

    def test_invalid_income(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, "money", 1000, 5000, "beginner")

    def test_infinite_income(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, float("inf"), 1000, 5000, "beginner")

    def test_negative_savings(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, 1000, -500, "beginner")

    def test_invalid_experience_type(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, 1000, 5000, 123)

    def test_invalid_experience(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, 1000, 5000, "expert")


if __name__ == "__main__":
    unittest.main()
