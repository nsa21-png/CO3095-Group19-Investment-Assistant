"""RHEMA-01 create_profile: equivalence partitioning.

Each test takes one value from a valid or invalid partition. The other
inputs stay valid.

Tool: unittest.
"""

import unittest

from investment_assistant.profiles import create_profile


class TestCreateProfile(unittest.TestCase):

    # Valid input partitions

    def test_valid_profile(self):
        profile = create_profile(
            "Alex", 25, 30000, 1200, 5000, "beginner",
        )
        self.assertEqual(profile.name, "Alex")
        self.assertEqual(profile.age, 25)

    def test_valid_intermediate(self):
        profile = create_profile(
            "Sarah", 35, 45000, 1500, 8000, "intermediate",
        )
        self.assertEqual(profile.experience, "intermediate")

    def test_valid_advanced(self):
        profile = create_profile(
            "James", 50, 70000, 2000, 15000, "advanced",
        )
        self.assertEqual(profile.experience, "advanced")

    def test_name_with_spaces(self):
        profile = create_profile(
            "  Alex  ", 25, 30000, 1200, 5000, "beginner",
        )
        self.assertEqual(profile.name, "Alex")

    # Invalid name partitions

    def test_empty_name(self):
        with self.assertRaises(ValueError):
            create_profile("", 25, 30000, 1200, 5000, "beginner")

    def test_numeric_name(self):
        with self.assertRaises(ValueError):
            create_profile(123, 25, 30000, 1200, 5000, "beginner")

    def test_long_name(self):
        with self.assertRaises(ValueError):
            create_profile("A" * 60, 25, 30000, 1200, 5000, "beginner")

    # Invalid age partitions

    def test_underage_profile(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 15, 30000, 1200, 5000, "beginner")

    def test_overage_profile(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 130, 30000, 1200, 5000, "beginner")

    def test_age_as_text(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", "25", 30000, 1200, 5000, "beginner")

    # Invalid financial partitions

    def test_negative_income(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, -500, 1200, 5000, "beginner")

    def test_negative_expenses(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, -100, 5000, "beginner")

    def test_negative_savings(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, 1200, -500, "beginner")

    def test_income_as_text(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, "invalid", 1200, 5000, "beginner")

    def test_infinite_income(self):
        with self.assertRaises(ValueError):
            create_profile(
                "Alex", 25, float("inf"), 1200, 5000, "beginner",
            )

    def test_nan_savings(self):
        with self.assertRaises(ValueError):
            create_profile(
                "Alex", 25, 30000, 1200, float("nan"), "beginner",
            )

    # Invalid experience partitions

    def test_invalid_experience(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, 1200, 5000, "expert")

    def test_numeric_experience(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, 1200, 5000, 123)


if __name__ == "__main__":
    unittest.main()
