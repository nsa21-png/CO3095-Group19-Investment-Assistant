"""RHEMA-01 create_profile: loop testing.

The loop checks three amounts, so the tests stop it in the first, second
and third iteration and also let it finish.

Tool: unittest.
"""

import unittest
from investment_assistant.profiles import create_profile


class TestLoopTesting(unittest.TestCase):

    def test_all_amounts_valid(self):
        profile = create_profile("Alex", 25, 30000, 1000, 5000, "beginner")
        self.assertEqual(profile.annual_income, 30000)
        self.assertEqual(profile.monthly_expenses, 1000)
        self.assertEqual(profile.savings, 5000)

    def test_first_iteration_invalid(self):
        with self.assertRaisesRegex(ValueError, "Annual income"):
            create_profile("Alex", 25, -100, 1000, 5000, "beginner")

    def test_second_iteration_invalid(self):
        with self.assertRaisesRegex(ValueError, "Monthly expenses"):
            create_profile("Alex", 25, 30000, -100, 5000, "beginner")

    def test_third_iteration_invalid(self):
        with self.assertRaisesRegex(ValueError, "Savings"):
            create_profile("Alex", 25, 30000, 1000, -100, "beginner")

    def test_all_amounts_zero(self):
        profile = create_profile("Alex", 25, 0, 0, 0, "beginner")
        self.assertEqual(profile.savings, 0)


if __name__ == "__main__":
    unittest.main()
