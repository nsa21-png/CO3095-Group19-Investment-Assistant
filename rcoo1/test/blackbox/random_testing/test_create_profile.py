import unittest
import random
from investment_assistant.profiles import create_profile


class TestRandomProfile(unittest.TestCase):

    def test_random_valid_ages(self):
        rng = random.Random(42)

        for _ in range(20):
            age = rng.randint(18, 120)
            profile = create_profile("Alex", age, 30000, 1000, 5000, "beginner")
            self.assertEqual(profile.age, age)

    def test_random_invalid_ages(self):
        rng = random.Random(42)

        for _ in range(20):
            age = rng.randint(0, 17)
            with self.assertRaises(ValueError):
                create_profile("Alex", age, 30000, 1000, 5000, "beginner")

    def test_random_savings(self):
        rng = random.Random(42)

        for _ in range(20):
            savings = rng.randint(0, 100000)
            profile = create_profile("Alex", 25, 30000, 1000, savings, "beginner")
            self.assertEqual(profile.savings, savings)


if __name__ == "__main__":
    unittest.main()