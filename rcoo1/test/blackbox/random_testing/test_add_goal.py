"""RHEMA-07 add_goal: random testing.

A fixed seed makes every run repeat the same inputs. Expected results come
from rules written separately in the test.

Tool: unittest.
"""

import random
import unittest

from investment_assistant.goals import add_goal


class AddGoalRandom(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(3095)

    def test_random_goals_stay_in_order(self):
        """Goals must stay sorted by priority and then deadline."""
        order = {"high": 0, "medium": 1, "low": 2}
        for _ in range(50):
            goals = []
            for number in range(self.rng.randint(1, 10)):
                target = self.rng.randint(1, 100000)
                saved = self.rng.randint(0, target - 1)
                result = add_goal(
                    goals,
                    f"Goal {number}",
                    target,
                    saved,
                    self.rng.randint(1, 50),
                    self.rng.choice(list(order)),
                )
                self.assertEqual(result["remaining"], target - saved)
                self.assertEqual(len(result["goals"]), len(goals) + 1)
                goals = result["goals"]
            keys = [(order[goal["priority"]], goal["years"]) for goal in goals]
            self.assertEqual(keys, sorted(keys))

    def test_random_reached_targets(self):
        """A target that is already reached must be rejected."""
        for _ in range(100):
            target = self.rng.randint(1, 100000)
            saved = target + self.rng.randint(0, 1000)
            with self.assertRaises(ValueError, msg=(target, saved)):
                add_goal([], "House", target, saved, 5, "low")


if __name__ == "__main__":
    unittest.main()
