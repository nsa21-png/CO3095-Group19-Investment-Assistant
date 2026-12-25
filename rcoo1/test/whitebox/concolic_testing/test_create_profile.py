import unittest
from investment_assistant.profiles import create_profile


class TestConcolicTesting(unittest.TestCase):

    # Starting input: all conditions are valid
    def test_initial_valid_profile(self):
        profile = create_profile("Alex", 25, 30000, 1000, 5000, "beginner")
        self.assertEqual(profile.age, 25)

    # Change age condition to age < 18
    def test_underage(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 17, 30000, 1000, 5000, "beginner")

    # Change age condition to age > 120
    def test_overage(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 121, 30000, 1000, 5000, "beginner")

    # Change income condition to income < 0
    def test_negative_income(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, -1, 1000, 5000, "beginner")

    # Change savings condition to savings < 0
    def test_negative_savings(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, 1000, -1, "beginner")

    # Change experience to an unsupported category
    def test_invalid_experience(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, 30000, 1000, 5000, "expert")


if __name__ == "__main__":
    unittest.main()