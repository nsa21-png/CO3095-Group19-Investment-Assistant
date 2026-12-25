import unittest
from investment_assistant.profiles import create_profile


class TestSymbolicExecution(unittest.TestCase):

    # Path 1: age < 18
    def test_underage_path(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 16, 30000, 1000, 5000, "beginner")

    # Path 2: age > 120
    def test_overage_path(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 125, 30000, 1000, 5000, "beginner")

    # Path 3: 18 <= age <= 120 and income < 0
    def test_negative_income_path(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 30, -500, 1000, 5000, "beginner")

    # Path 4: valid age and expenses < 0
    def test_negative_expenses_path(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 30, 30000, -100, 5000, "beginner")

    # Path 5: valid age and savings < 0
    def test_negative_savings_path(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 30, 30000, 1000, -200, "beginner")

    # Path 6: all inputs satisfy validation rules
    def test_valid_profile_path(self):
        profile = create_profile("Alex", 30, 30000, 1000, 5000, "beginner")
        self.assertEqual(profile.age, 30)
        self.assertEqual(profile.savings, 5000)


if __name__ == "__main__":
    unittest.main()

