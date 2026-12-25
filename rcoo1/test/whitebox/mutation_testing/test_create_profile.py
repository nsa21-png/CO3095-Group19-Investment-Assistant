"""RHEMA-01 create_profile: mutation testing.

Four copies of the function each have one relational operator changed
(ROR). A mutant is killed when a boundary input gives a different result
from the original.

Tool: unittest.
"""

import inspect
import unittest

from investment_assistant import profiles


def create_mutant(original, replacement):
    """Create a faulty copy of the profile function."""
    source = inspect.getsource(profiles.create_profile)

    if source.count(original) != 1:
        raise ValueError("Mutation target was not found exactly once.")

    source = source.replace(original, replacement, 1)
    namespace = vars(profiles).copy()
    exec(source, namespace)

    return namespace["create_profile"]


# Mutant 1: Rejects age 18
mutant_one = create_mutant("age < 18", "age <= 18")

# Mutant 2: Rejects age 120
mutant_two = create_mutant("age > 120", "age >= 120")

# Mutant 3: Rejects a name containing exactly 50 characters
mutant_three = create_mutant(
    "len(name.strip()) > 50",
    "len(name.strip()) >= 50",
)

# Mutant 4: Rejects zero financial amounts
mutant_four = create_mutant("value < 0", "value <= 0")


class TestMutationTesting(unittest.TestCase):

    def test_mutant_one(self):
        data = ("Alex", 18, 30000, 1000, 5000, "beginner")

        profile = profiles.create_profile(*data)
        self.assertEqual(profile.age, 18)

        with self.assertRaisesRegex(ValueError, "Age"):
            mutant_one(*data)

    def test_mutant_two(self):
        data = ("Alex", 120, 30000, 1000, 5000, "beginner")

        profile = profiles.create_profile(*data)
        self.assertEqual(profile.age, 120)

        with self.assertRaisesRegex(ValueError, "Age"):
            mutant_two(*data)

    def test_mutant_three(self):
        data = ("A" * 50, 25, 30000, 1000, 5000, "beginner")

        profile = profiles.create_profile(*data)
        self.assertEqual(len(profile.name), 50)

        with self.assertRaisesRegex(ValueError, "Name"):
            mutant_three(*data)

    def test_mutant_four(self):
        data = ("Alex", 25, 30000, 1000, 0, "beginner")

        profile = profiles.create_profile(*data)
        self.assertEqual(profile.savings, 0)

        with self.assertRaisesRegex(ValueError, "Savings"):
            mutant_four(*data)

    def test_negative_income(self):
        with self.assertRaises(ValueError):
            profiles.create_profile(
                "Alex", 25, -1, 1000, 5000, "beginner",
            )

    def test_empty_name(self):
        with self.assertRaises(ValueError):
            profiles.create_profile(
                "", 25, 30000, 1000, 5000, "beginner",
            )

    def test_long_name(self):
        with self.assertRaises(ValueError):
            profiles.create_profile(
                "A" * 51, 25, 30000, 1000, 5000, "beginner",
            )

    def test_invalid_age_type(self):
        with self.assertRaises(ValueError):
            profiles.create_profile(
                "Alex", "25", 30000, 1000, 5000, "beginner",
            )

    def test_underage(self):
        with self.assertRaises(ValueError):
            profiles.create_profile(
                "Alex", 17, 30000, 1000, 5000, "beginner",
            )

    def test_invalid_income_type(self):
        with self.assertRaises(ValueError):
            profiles.create_profile(
                "Alex", 25, "money", 1000, 5000, "beginner",
            )

    def test_infinite_income(self):
        with self.assertRaises(ValueError):
            profiles.create_profile(
                "Alex", 25, float("inf"), 1000, 5000, "beginner",
            )

    def test_invalid_experience_type(self):
        with self.assertRaises(ValueError):
            profiles.create_profile(
                "Alex", 25, 30000, 1000, 5000, 123,
            )

    def test_invalid_experience(self):
        with self.assertRaises(ValueError):
            profiles.create_profile(
                "Alex", 25, 30000, 1000, 5000, "expert",
            )


if __name__ == "__main__":
    unittest.main()
