"""RHEMA-01 create_profile: boundary value analysis.

Each limit for age, name length and money is tested on, just below and
just above the edge.

Tool: unittest.
"""

import unittest

from investment_assistant.profiles import create_profile


class TestProfileBoundaries(unittest.TestCase):

    # Age boundaries

    def test_age_below_minimum(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 17, 30000, 1000, 5000, "beginner")

    def test_age_at_minimum(self):
        profile = create_profile("Alex", 18, 30000, 1000, 5000, "beginner")
        self.assertEqual(profile.age, 18)

    def test_age_above_minimum(self):
        profile = create_profile("Alex", 19, 30000, 1000, 5000, "beginner")
        self.assertEqual(profile.age, 19)

    def test_age_below_maximum(self):
        profile = create_profile("Alex", 119, 30000, 1000, 5000, "beginner")
        self.assertEqual(profile.age, 119)

    def test_age_at_maximum(self):
        profile = create_profile("Alex", 120, 30000, 1000, 5000, "beginner")
        self.assertEqual(profile.age, 120)

    def test_age_above_maximum(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 121, 30000, 1000, 5000, "beginner")

    # Name length boundaries

    def test_empty_name(self):
        with self.assertRaises(ValueError):
            create_profile("", 25, 30000, 1000, 5000, "beginner")

    def test_one_character_name(self):
        profile = create_profile("A", 25, 30000, 1000, 5000, "beginner")
        self.assertEqual(profile.name, "A")

    def test_name_below_maximum(self):
        name = "A" * 49
        profile = create_profile(name, 25, 30000, 1000, 5000, "beginner")
        self.assertEqual(len(profile.name), 49)

    def test_name_at_maximum(self):
        name = "A" * 50
        profile = create_profile(name, 25, 30000, 1000, 5000, "beginner")
        self.assertEqual(len(profile.name), 50)

    def test_name_above_maximum(self):
        with self.assertRaises(ValueError):
            create_profile("A" * 51, 25, 30000, 1000, 5000, "beginner")

    # Annual income boundaries

    def test_income_below_zero(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, -0.01, 1000, 5000, "beginner")

    def test_income_at_zero(self):
        profile = create_profile("Alex", 25, 0, 1000, 5000, "beginner")
        self.assertEqual(profile.annual_income, 0)

    def test_income_above_zero(self):
        profile = create_profile("Alex", 25, 0.01, 1000, 5000, "beginner")
        self.assertEqual(profile.annual_income, 0.01)

    # Monthly expense boundaries

    def test_expenses_below_zero(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, -0.01, 5000, "beginner")

    def test_expenses_at_zero(self):
        profile = create_profile("Alex", 25, 30000, 0, 5000, "beginner")
        self.assertEqual(profile.monthly_expenses, 0)

    def test_expenses_above_zero(self):
        profile = create_profile("Alex", 25, 30000, 0.01, 5000, "beginner")
        self.assertEqual(profile.monthly_expenses, 0.01)

    # Savings boundaries

    def test_savings_below_zero(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, 1000, -0.01, "beginner")

    def test_savings_at_zero(self):
        profile = create_profile("Alex", 25, 30000, 1000, 0, "beginner")
        self.assertEqual(profile.savings, 0)

    def test_savings_above_zero(self):
        profile = create_profile("Alex", 25, 30000, 1000, 0.01, "beginner")
        self.assertEqual(profile.savings, 0.01)


if __name__ == "__main__":
    unittest.main()
