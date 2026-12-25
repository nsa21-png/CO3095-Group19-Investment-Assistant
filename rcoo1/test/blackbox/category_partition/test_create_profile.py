"""RHEMA-01 create_profile: category partition.

Each test uses one of the 20 frames in create_profile_frames.txt, which
come from create_profile.tsl.

Tool: unittest.
"""

import unittest

from investment_assistant.profiles import create_profile


class TestCategoryPartition(unittest.TestCase):
    """Tests based on the 20 TSLGenerator test frames."""

    def setUp(self):
        self.data = {
            "name": "Alex",
            "age": 25,
            "annual_income": 30000,
            "monthly_expenses": 1000,
            "savings": 5000,
            "experience": "beginner",
        }

    def check_invalid(self, field, value):
        self.data[field] = value
        with self.assertRaises(ValueError):
            create_profile(**self.data)

    # Test Case 1
    def test_01_empty_name(self):
        self.check_invalid("name", "")

    # Test Case 2
    def test_02_long_name(self):
        self.check_invalid("name", "A" * 51)

    # Test Case 3
    def test_03_non_text_name(self):
        self.check_invalid("name", 123)

    # Test Case 4
    def test_04_underage(self):
        self.check_invalid("age", 17)

    # Test Case 5
    def test_05_overage(self):
        self.check_invalid("age", 121)

    # Test Case 6
    def test_06_non_integer_age(self):
        self.check_invalid("age", 25.5)

    # Test Case 7
    def test_07_negative_income(self):
        self.check_invalid("annual_income", -100)

    # Test Case 8
    def test_08_non_numeric_income(self):
        self.check_invalid("annual_income", "money")

    # Test Case 9
    def test_09_non_finite_income(self):
        self.check_invalid("annual_income", float("inf"))

    # Test Case 10
    def test_10_negative_expenses(self):
        self.check_invalid("monthly_expenses", -100)

    # Test Case 11
    def test_11_non_numeric_expenses(self):
        self.check_invalid("monthly_expenses", "invalid")

    # Test Case 12
    def test_12_non_finite_expenses(self):
        self.check_invalid("monthly_expenses", float("inf"))

    # Test Case 13
    def test_13_negative_savings(self):
        self.check_invalid("savings", -100)

    # Test Case 14
    def test_14_non_numeric_savings(self):
        self.check_invalid("savings", "invalid")

    # Test Case 15
    def test_15_non_finite_savings(self):
        self.check_invalid("savings", float("inf"))

    # Test Case 16
    def test_16_unsupported_experience(self):
        self.check_invalid("experience", "expert")

    # Test Case 17
    def test_17_non_text_experience(self):
        self.check_invalid("experience", 123)

    # Test Case 18
    def test_18_beginner_profile(self):
        profile = create_profile(**self.data)
        self.assertEqual(profile.name, "Alex")
        self.assertEqual(profile.experience, "beginner")

    # Test Case 19
    def test_19_intermediate_profile(self):
        self.data["experience"] = "intermediate"
        profile = create_profile(**self.data)
        self.assertEqual(profile.experience, "intermediate")

    # Test Case 20
    def test_20_advanced_profile(self):
        self.data["experience"] = "advanced"
        profile = create_profile(**self.data)
        self.assertEqual(profile.experience, "advanced")


if __name__ == "__main__":
    unittest.main()
