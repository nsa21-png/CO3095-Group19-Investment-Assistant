"""RHEMA-04 final_risk_profile: random testing.

A fixed seed makes every run repeat the same inputs. Expected results come
from rules written separately in the test.

Tool: unittest.
"""

import random
import unittest

from investment_assistant.risk_profile import final_risk_profile


class FinalRiskProfileRandom(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(3095)

    def test_random_never_exceeds_either_level(self):
        """The final level must never be above tolerance or capacity."""
        order = {"low": 0, "medium": 1, "high": 2}
        for _ in range(300):
            tolerance = self.rng.choice(list(order))
            capacity = self.rng.choice(list(order))
            experience = self.rng.choice(
                ["beginner", "intermediate", "advanced"]
            )
            consistent = self.rng.choice([True, False])
            data = (tolerance, capacity, experience, consistent)
            level = order[final_risk_profile(*data)["level"]]
            expected = min(order[tolerance], order[capacity])
            if experience == "beginner" or not consistent:
                expected = min(expected, 1)
            self.assertEqual(level, expected, data)

    def test_random_unknown_words(self):
        """Random text must never be accepted as a level."""
        for _ in range(100):
            word = "".join(self.rng.choices("abcxyz", k=5))
            with self.assertRaises(ValueError, msg=word):
                final_risk_profile(word, "low", "beginner", True)


if __name__ == "__main__":
    unittest.main()
