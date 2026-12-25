"""RHEMA-01 create_profile: random testing.

A fixed seed makes every run repeat the same random valid and invalid
inputs.

Tool: unittest.
"""

import random
import unittest

from investment_assistant.profiles import create_profile


class TestRandomProfile(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(42)

    def test_random_valid_profiles(self):
        for _ in range(20):
            age = self.rng.randint(18, 120)
            income = self.rng.randint(0, 150000)
            expenses = self.rng.randint(0, 5000)
            savings = self.rng.randint(0, 100000)
            experience = self.rng.choice(
                ["beginner", "intermediate", "advanced"]
            )

            profile = create_profile(
                "Alex", age, income, expenses, savings, experience
            )

            self.assertEqual(profile.age, age)
            self.assertEqual(profile.annual_income, income)
            self.assertEqual(profile.monthly_expenses, expenses)
            self.assertEqual(profile.savings, savings)
            self.assertEqual(profile.experience, experience)

    def test_random_underage(self):
        for _ in range(20):
            age = self.rng.randint(0, 17)
            with self.assertRaises(ValueError):
                create_profile(
                    "Alex", age, 30000, 1000, 5000, "beginner"
                )

    def test_random_overage(self):
        for _ in range(20):
            age = self.rng.randint(121, 200)
            with self.assertRaises(ValueError):
                create_profile(
                    "Alex", age, 30000, 1000, 5000, "beginner"
                )

    def test_random_invalid_age_type(self):
        for _ in range(20):
            age = self.rng.randint(18, 120) + 0.5
            with self.assertRaises(ValueError):
                create_profile(
                    "Alex", age, 30000, 1000, 5000, "beginner"
                )

    def test_random_long_names(self):
        for _ in range(20):
            name = "A" * self.rng.randint(51, 100)
            with self.assertRaises(ValueError):
                create_profile(
                    name, 25, 30000, 1000, 5000, "beginner"
                )

    def test_random_blank_names(self):
        for _ in range(20):
            name = " " * self.rng.randint(1, 20)
            with self.assertRaises(ValueError):
                create_profile(
                    name, 25, 30000, 1000, 5000, "beginner"
                )

    def test_random_negative_income(self):
        for _ in range(20):
            income = self.rng.randint(-100000, -1)
            with self.assertRaises(ValueError):
                create_profile(
                    "Alex", 25, income, 1000, 5000, "beginner"
                )

    def test_random_negative_expenses(self):
        for _ in range(20):
            expenses = self.rng.randint(-5000, -1)
            with self.assertRaises(ValueError):
                create_profile(
                    "Alex", 25, 30000, expenses, 5000, "beginner"
                )

    def test_random_negative_savings(self):
        for _ in range(20):
            savings = self.rng.randint(-100000, -1)
            with self.assertRaises(ValueError):
                create_profile(
                    "Alex", 25, 30000, 1000, savings, "beginner"
                )

    def test_random_invalid_income_type(self):
        for _ in range(20):
            income = self.rng.choice(["money", "unknown", None, True])
            with self.assertRaises(ValueError):
                create_profile(
                    "Alex", 25, income, 1000, 5000, "beginner"
                )

    def test_random_non_finite_values(self):
        for _ in range(20):
            income = self.rng.choice(
                [float("inf"), float("-inf"), float("nan")]
            )
            with self.assertRaises(ValueError):
                create_profile(
                    "Alex", 25, income, 1000, 5000, "beginner"
                )

    def test_random_invalid_experience(self):
        for _ in range(20):
            experience = self.rng.choice(
                ["expert", "unknown", "professional", "none"]
            )
            with self.assertRaises(ValueError):
                create_profile(
                    "Alex", 25, 30000, 1000, 5000, experience
                )

    def test_random_experience_type(self):
        for _ in range(20):
            experience = self.rng.randint(1, 100)
            with self.assertRaises(ValueError):
                create_profile(
                    "Alex", 25, 30000, 1000, 5000, experience
                )


if __name__ == "__main__":
    unittest.main()
