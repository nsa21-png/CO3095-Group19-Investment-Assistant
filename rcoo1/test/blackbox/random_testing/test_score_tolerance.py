"""RHEMA-02 score_tolerance: random testing.

A fixed seed makes every run repeat the same inputs. Expected results come
from rules written separately in the test.

Tool: unittest.
"""

import unittest
import random
from investment_assistant.risk_tolerance import score_tolerance


class ScoreToleranceRandom(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(3095)

    def test_random_valid_answers(self):
        """The level must match thresholds worked out here."""
        for _ in range(200):
            answers = [self.rng.randint(1, 4) for _ in range(5)]
            total = sum(answers)
            level = "low" if total < 10 else "medium" if total < 16 else "high"
            result = score_tolerance(answers)
            self.assertEqual(result["score"], total, answers)
            self.assertEqual(result["level"], level, answers)
            self.assertEqual(
                result["consistent"],
                abs(answers[0] - answers[1]) != 3,
                answers,
            )

    def test_random_invalid_answers(self):
        """One answer outside 1 to 4 must always be rejected."""
        for _ in range(100):
            answers = [self.rng.randint(1, 4) for _ in range(5)]
            bad = self.rng.choice(
                [self.rng.randint(-50, 0), self.rng.randint(5, 50)]
            )
            answers[self.rng.randrange(5)] = bad
            with self.assertRaises(ValueError, msg=answers):
                score_tolerance(answers)


if __name__ == "__main__":
    unittest.main()
