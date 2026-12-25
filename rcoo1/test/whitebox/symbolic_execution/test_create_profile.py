"""
Symbolic execution for create_profile.

Symbolic variables:
N = name
A = age
I = annual income
E = monthly expenses
S = savings
X = investment experience

Validation decision tree:

Each failed check ends at the specified path.
Each passed check continues to the next decision.

01. N is text?              No -> P01
02. N is not blank?         No -> P02
03. Length of N <= 50?      No -> P03
04. A is an integer?        No -> P04
05. A >= 18?                No -> P05
06. A <= 120?               No -> P06
07. I is numeric?           No -> P07
08. I is finite?            No -> P08
09. I >= 0?                 No -> P09
10. E is numeric?           No -> P10
11. E is finite?            No -> P11
12. E >= 0?                 No -> P12
13. S is numeric?           No -> P13
14. S is finite?            No -> P14
15. S >= 0?                 No -> P15
16. X is text?              No -> P16
17. X is supported?         No -> P17
18. All checks passed       Yes -> P18

Name length is checked after removing surrounding spaces.
Experience is checked after trimming and converting to lowercase.

P01-P17 raise ValueError.
P18 returns an InvestorProfile.
"""

import unittest

from investment_assistant.profiles import create_profile


class TestSymbolicExecution(unittest.TestCase):

    def test_p01_non_text_name(self):
        with self.assertRaisesRegex(ValueError, "Name"):
            create_profile(123, 25, 30000, 1000, 5000, "beginner")

    def test_p02_blank_name(self):
        with self.assertRaisesRegex(ValueError, "Name"):
            create_profile("   ", 25, 30000, 1000, 5000, "beginner")

    def test_p03_long_name(self):
        with self.assertRaisesRegex(ValueError, "Name"):
            create_profile(
                "A" * 51, 25, 30000, 1000, 5000, "beginner",
            )

    def test_p04_invalid_age_type(self):
        with self.assertRaisesRegex(ValueError, "whole number"):
            create_profile("Alex", 25.5, 30000, 1000, 5000, "beginner")

    def test_p05_underage(self):
        with self.assertRaisesRegex(ValueError, "between"):
            create_profile("Alex", 17, 30000, 1000, 5000, "beginner")

    def test_p06_overage(self):
        with self.assertRaisesRegex(ValueError, "between"):
            create_profile("Alex", 121, 30000, 1000, 5000, "beginner")

    def test_p07_invalid_income_type(self):
        with self.assertRaisesRegex(ValueError, "Annual income"):
            create_profile("Alex", 25, "money", 1000, 5000, "beginner")

    def test_p08_infinite_income(self):
        with self.assertRaisesRegex(ValueError, "Annual income"):
            create_profile(
                "Alex", 25, float("inf"), 1000, 5000, "beginner",
            )

    def test_p09_negative_income(self):
        with self.assertRaisesRegex(ValueError, "Annual income"):
            create_profile("Alex", 25, -100, 1000, 5000, "beginner")

    def test_p10_invalid_expenses_type(self):
        with self.assertRaisesRegex(ValueError, "Monthly expenses"):
            create_profile(
                "Alex", 25, 30000, "invalid", 5000, "beginner",
            )

    def test_p11_infinite_expenses(self):
        with self.assertRaisesRegex(ValueError, "Monthly expenses"):
            create_profile(
                "Alex", 25, 30000, float("inf"), 5000, "beginner",
            )

    def test_p12_negative_expenses(self):
        with self.assertRaisesRegex(ValueError, "Monthly expenses"):
            create_profile("Alex", 25, 30000, -100, 5000, "beginner")

    def test_p13_invalid_savings_type(self):
        with self.assertRaisesRegex(ValueError, "Savings"):
            create_profile(
                "Alex", 25, 30000, 1000, "invalid", "beginner",
            )

    def test_p14_infinite_savings(self):
        with self.assertRaisesRegex(ValueError, "Savings"):
            create_profile(
                "Alex", 25, 30000, 1000, float("inf"), "beginner",
            )

    def test_p15_negative_savings(self):
        with self.assertRaisesRegex(ValueError, "Savings"):
            create_profile("Alex", 25, 30000, 1000, -100, "beginner")

    def test_p16_invalid_experience_type(self):
        with self.assertRaisesRegex(ValueError, "Experience"):
            create_profile("Alex", 25, 30000, 1000, 5000, 123)

    def test_p17_unsupported_experience(self):
        with self.assertRaisesRegex(ValueError, "Invalid investment"):
            create_profile("Alex", 25, 30000, 1000, 5000, "expert")

    def test_p18_valid_profile(self):
        profile = create_profile(
            "Alex", 25, 30000, 1000, 5000, "beginner",
        )

        self.assertEqual(profile.name, "Alex")
        self.assertEqual(profile.age, 25)
        self.assertEqual(profile.annual_income, 30000)
        self.assertEqual(profile.monthly_expenses, 1000)
        self.assertEqual(profile.savings, 5000)
        self.assertEqual(profile.experience, "beginner")


if __name__ == "__main__":
    unittest.main()