"""RHEMA-08 goal_feasibility: category partition.

The tests follow the frames in goal_feasibility_frames.txt, which come from
the categories and choices in goal_feasibility.tsl.

Tool: unittest.
"""

import unittest

from investment_assistant.goal_feasibility import goal_feasibility
from rcoo1.test.function_checks import FunctionTestCase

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


class GoalFeasibilityCategories(FunctionTestCase):

    function = staticmethod(goal_feasibility)
    seed = {
        "goal": goal(12000, 0, 5),
        "monthly": 200,
        "affordable": 300,
        "rate": 0,
    }

    # Frame 1 <single>. Amount saved: Some
    def test_01_amount_saved_some(self):
        self.check(
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 100,
                "years_needed": 5,
                "warning": "",
            },
            goal=goal(12000, 6000, 5),
            monthly=100,
        )

    # Frame 2 <single>. Deadline: Under 5 years
    def test_02_deadline_under_5_years(self):
        self.check(
            {
                "status": "on track",
                "projected": 4800,
                "monthly_needed": 200,
                "years_needed": 2,
                "warning": "",
            },
            goal=goal(4800, 0, 2),
        )

    # Frame 3 <single>. Planned saving: Too little
    def test_03_planned_saving_too_little(self):
        self.check(
            {
                "status": "save more",
                "projected": 3000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            },
            monthly=50,
        )

    # Frame 4 <single>. Planned saving: None
    def test_04_planned_saving_none(self):
        self.check(
            {
                "status": "save more",
                "projected": 0,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            },
            monthly=0,
        )

    # Frame 5 <error>. Planned saving: More than affordable
    def test_05_planned_saving_more_than_affordable(self):
        self.check_error("more than you can afford", monthly=500)

    # Frame 6 <error>. Planned saving: Negative
    def test_06_planned_saving_negative(self):
        self.check_error("Monthly saving cannot", monthly=-1)

    # Frame 7 <error>. Planned saving: Not a number
    def test_07_planned_saving_not_a_number(self):
        self.check_error("Monthly saving must be a number", monthly=None)

    # Frame 8 <single>. Affordable saving: Reaches target later
    def test_08_affordable_saving_reaches_target_later(self):
        self.check(
            {
                "status": "extend deadline",
                "projected": 6000,
                "monthly_needed": 200,
                "years_needed": 7,
                "warning": "",
            },
            monthly=100,
            affordable=150,
        )

    # Frame 9 <single>. Affordable saving: Never reaches target
    def test_09_affordable_saving_never_reaches_target(self):
        self.check(
            {
                "status": "unrealistic",
                "projected": 300,
                "monthly_needed": 200,
                "years_needed": None,
                "warning": "",
            },
            monthly=5,
            affordable=10,
        )

    # Frame 10 <error>. Affordable saving: Not a number
    def test_10_affordable_saving_not_a_number(self):
        self.check_error(
            "Affordable saving must be a number", affordable="300"
        )

    # Frame 11 <single>. Growth: Above 0 with 5 years or more
    def test_11_growth_above_0_with_5_years_or_more(self):
        self.check(
            {
                "status": "on track",
                "projected": 16105.1,
                "monthly_needed": 0,
                "years_needed": 5,
                "warning": "",
            },
            goal=goal(15000, 10000, 5),
            monthly=0,
            rate=10,
        )

    # Frame 12 <single>. Growth: Above 0 with under 5 years
    def test_12_growth_above_0_with_under_5_years(self):
        self.check(
            {
                "status": "on track",
                "projected": 12100,
                "monthly_needed": 0,
                "years_needed": 2,
                "warning": WARNING,
            },
            goal=goal(12000, 10000, 2),
            monthly=0,
            rate=10,
        )

    # Frame 13 <error>. Growth: Above 20
    def test_13_growth_above_20(self):
        self.check_error("Growth rate must be from", rate=21)

    # Frame 14 <error>. Growth: Negative
    def test_14_growth_negative(self):
        self.check_error("Growth rate cannot", rate=-1)

    # Frame 15. First choice of every category
    def test_15_all_first_choices(self):
        self.check(
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            }
        )


if __name__ == "__main__":
    unittest.main()
