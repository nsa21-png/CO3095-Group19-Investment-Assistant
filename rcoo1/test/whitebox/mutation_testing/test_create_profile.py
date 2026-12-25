import unittest
from investment_assistant.profiles import create_profile


class TestMutationTesting(unittest.TestCase):

    def test_minimum_age(self):
        profile = create_profile("Alex", 18, 30000, 1000, 5000, "beginner")
        self.assertEqual(profile.age, 18)

    def test_maximum_age(self):
        profile = create_profile("Alex", 120, 30000, 1000, 5000, "beginner")
        self.assertEqual(profile.age, 120)

    def test_zero_savings(self):
        profile = create_profile("Alex", 25, 30000, 1000, 0, "beginner")
        self.assertEqual(profile.savings, 0)

    def test_maximum_name_length(self):
        name = "A" * 50
        profile = create_profile(name, 25, 30000, 1000, 5000, "beginner")
        self.assertEqual(len(profile.name), 50)

    def test_negative_income(self):
        with self.assertRaises(ValueError):
            create_profile("Alex", 25, -1, 1000, 5000, "beginner")


if __name__ == "__main__":
    unittest.main()