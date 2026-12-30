"""RHEMA-06 update_profile: random testing.

A fixed seed makes every run repeat the same inputs. Expected results come
from rules written separately in the test.

Tool: unittest.
"""

import random
import unittest

from investment_assistant.profiles import create_profile
from investment_assistant.profile_updates import update_profile


class UpdateProfileRandom(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(3095)

    def test_random_changes(self):
        """Pick new values and work out the answer in a separate way."""
        choices = {
            "name": ["Alex", "Sam", "Jo"],
            "age": [30, 31, 80],
            "annual_income": [30000, 0, 45000],
            "monthly_expenses": [1500, 900],
            "savings": [5000, 5001, 0],
            "experience": ["beginner", "advanced"],
        }
        profile = create_profile("Alex", 30, 30000, 1500, 5000, "beginner")
        for _ in range(300):
            fields = self.rng.sample(list(choices), self.rng.randint(1, 6))
            changes = {
                field: self.rng.choice(choices[field]) for field in fields
            }
            # The first choice for each field is the value it already has.
            different = {
                field
                for field, value in changes.items()
                if value != choices[field][0]
            }
            if not different:
                with self.assertRaises(ValueError, msg=changes):
                    update_profile(profile, changes)
                continue
            result = update_profile(profile, changes)
            self.assertEqual(set(result["changed"]), different)
            self.assertEqual(result["check_risk"], "experience" in different)
            self.assertEqual(
                result["check_capacity"],
                bool(
                    different
                    & {"annual_income", "monthly_expenses", "savings"}
                ),
            )

    def test_random_unknown_details(self):
        """Random field names must be rejected."""
        profile = create_profile("Alex", 30, 30000, 1500, 5000, "beginner")
        for _ in range(100):
            field = "".join(self.rng.choices("qwxyz", k=6))
            with self.assertRaises(ValueError, msg=field):
                update_profile(profile, {field: 1})


if __name__ == "__main__":
    unittest.main()
