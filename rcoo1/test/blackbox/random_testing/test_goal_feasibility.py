"""RHEMA-08 goal_feasibility: random testing.

A fixed seed makes every run repeat the same inputs. Expected results come
from project_growth (NED-01), which is a separate calculator.

Tool: unittest.
"""

import random
import unittest

from investment_assistant.calculators import project_growth
from investment_assistant.goal_feasibility import goal_feasibility

WARNING = "Money needed within 5 years is usually safer in savings."


def goal(target, saved, years):
    """Return a goal like the ones made by add_goal."""
    return {
        "name": "House",
        "target": target,
        "saved": saved,
        "years": years,
        "priority": "high",
    }


class GoalFeasibilityRandom(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(3095)

    def random_input(self):
        """Return a goal and a plan that are always allowed."""
        target = self.rng.randint(1000, 100000)
        saved = self.rng.randint(0, target - 1)
        affordable = self.rng.randint(1, 600)
        return (
            goal(target, saved, self.rng.randint(1, 50)),
            self.rng.randint(1, affordable),
            affordable,
            self.rng.choice([0, self.rng.uniform(0.1, 20)]),
        )

    def test_random_plans_match_the_growth_calculator(self):
        """The status must match project_growth, a separate calculator."""
        for _ in range(200):
            aim, monthly, affordable, rate = self.random_input()
            result = goal_feasibility(aim, monthly, affordable, rate)

            def value(saving, years):
                return project_growth(aim["saved"], saving, rate, years)[
                    "final_value"
                ]

            if value(monthly, aim["years"]) >= aim["target"]:
                expected = "on track"
            elif value(affordable, aim["years"]) >= aim["target"]:
                expected = "save more"
            elif value(affordable, 50) >= aim["target"]:
                expected = "extend deadline"
            else:
                expected = "unrealistic"
            data = (aim, monthly, affordable, rate)
            self.assertEqual(result["status"], expected, data)
            self.assertEqual(
                result["projected"], value(monthly, aim["years"]), data
            )
            soon = aim["years"] < 5 and rate > 0
            self.assertEqual(result["warning"], WARNING if soon else "")

    def test_random_needed_saving_reaches_the_target(self):
        """Saving the amount needed must always be on track."""
        for _ in range(200):
            aim, monthly, affordable, rate = self.random_input()
            needed = goal_feasibility(aim, monthly, affordable, rate)[
                "monthly_needed"
            ]
            result = goal_feasibility(aim, needed, needed, rate)
            self.assertEqual(result["status"], "on track", (aim, rate))

    def test_random_plans_that_are_not_allowed(self):
        """Costly plans and high growth must be rejected."""
        for _ in range(100):
            aim, _, affordable, _ = self.random_input()
            costly = affordable + self.rng.uniform(0.01, 500)
            with self.assertRaises(ValueError):
                goal_feasibility(aim, costly, affordable, 5)
            with self.assertRaises(ValueError):
                goal_feasibility(
                    aim, 0, affordable, self.rng.uniform(20.01, 100)
                )


if __name__ == "__main__":
    unittest.main()
