"""RHEMA-01 create_profile: concolic testing.

The first test runs a valid seed input. Each later test negates one
condition. See concolic_trace.md.

Tool: unittest.
"""

import unittest

from investment_assistant.profiles import create_profile


class TestConcolicTesting(unittest.TestCase):
    """Manual concolic testing using a valid seed input.

    Start with a successful execution and negate one
    validation condition at a time, preserving earlier
    conditions to explore alternative paths.
    """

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

    # P18: Initial concrete execution
    def test_01_valid_seed(self):
        profile = create_profile(**self.data)
        self.assertEqual(profile.name, "Alex")
        self.assertEqual(profile.age, 25)
        self.assertEqual(profile.annual_income, 30000)
        self.assertEqual(profile.monthly_expenses, 1000)
        self.assertEqual(profile.savings, 5000)
        self.assertEqual(profile.experience, "beginner")

    # P17: Negate supported experience
    def test_02_invalid_experience(self):
        self.check_invalid("experience", "expert")

    # P16: Negate experience type
    def test_03_experience_type(self):
        self.check_invalid("experience", 123)

    # P15: Negate savings >= 0
    def test_04_negative_savings(self):
        self.check_invalid("savings", -100)

    # P14: Negate finite savings
    def test_05_infinite_savings(self):
        self.check_invalid("savings", float("inf"))

    # P13: Negate numeric savings
    def test_06_savings_type(self):
        self.check_invalid("savings", "invalid")

    # P12: Negate expenses >= 0
    def test_07_negative_expenses(self):
        self.check_invalid("monthly_expenses", -100)

    # P11: Negate finite expenses
    def test_08_infinite_expenses(self):
        self.check_invalid("monthly_expenses", float("inf"))

    # P10: Negate numeric expenses
    def test_09_expenses_type(self):
        self.check_invalid("monthly_expenses", "invalid")

    # P09: Negate income >= 0
    def test_10_negative_income(self):
        self.check_invalid("annual_income", -100)

    # P08: Negate finite income
    def test_11_infinite_income(self):
        self.check_invalid("annual_income", float("inf"))

    # P07: Negate numeric income
    def test_12_income_type(self):
        self.check_invalid("annual_income", "money")

    # P06: Negate age <= 120
    def test_13_overage(self):
        self.check_invalid("age", 121)

    # P05: Negate age >= 18
    def test_14_underage(self):
        self.check_invalid("age", 17)

    # P04: Negate integer age
    def test_15_age_type(self):
        self.check_invalid("age", 25.5)

    # P03: Negate maximum name length
    def test_16_long_name(self):
        self.check_invalid("name", "A" * 51)

    # P02: Negate non-empty name
    def test_17_empty_name(self):
        self.check_invalid("name", "   ")

    # P01: Negate text name
    def test_18_name_type(self):
        self.check_invalid("name", 123)


if __name__ == "__main__":
    unittest.main()
