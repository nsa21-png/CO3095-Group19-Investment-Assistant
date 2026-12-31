"""RHEMA-01 create_profile: condition testing.

Each part of a compound condition, such as age < 18 or age > 120, is
tested on its own.

Tool: unittest.
"""

import unittest
from investment_assistant.profiles import create_profile


class TestConditionTesting(unittest.TestCase):

    def test_name_not_string(self):
        with self.assertRaises(ValueError):
            create_profile(123, 25, 30000, 1000, 5000, "beginner")

    def test_name_empty(self):
        with self.assertRaises(ValueError):
            create_profile("", 25, 30000, 1000, 5000, "beginner")

    def test_valid_name(self):
        profile = create_profile("Alex", 25, 30000, 1000, 5000, "beginner")
        self.assertEqual(profile.name, "Alex")

    def test_age_below_range(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 17, 30000, 1000, 5000, "beginner")

    def test_age_above_range(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 121, 30000, 1000, 5000, "beginner")

    def test_age_within_range(self):
        profile = create_profile("Alex", 30, 30000, 1000, 5000, "beginner")
        self.assertEqual(profile.age, 30)

    def test_negative_income(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, -1000, 1000, 5000, "beginner")

    def test_zero_income(self):
        profile = create_profile("Alex", 25, 0, 1000, 5000, "beginner")
        self.assertEqual(profile.annual_income, 0)


if __name__ == "__main__":
    unittest.main()
