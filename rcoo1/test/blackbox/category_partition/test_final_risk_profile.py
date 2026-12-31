"""RHEMA-04 final_risk_profile: category partition.

The tests follow the frames in final_risk_profile_frames.txt, which come from
the categories and choices in final_risk_profile.tsl.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_profile import final_risk_profile
from rcoo1.test.function_checks import FunctionTestCase


class FinalRiskProfileCategories(FunctionTestCase):

    function = staticmethod(final_risk_profile)
    seed = {
        "tolerance": "high",
        "capacity": "high",
        "experience": "advanced",
        "consistent": True,
    }

    # Frame 1 <single>. Tolerance: Medium
    def test_01_tolerance_medium(self):
        self.check(
            {"level": "medium", "limited_by": "tolerance"}, tolerance="medium"
        )

    # Frame 2 <single>. Tolerance: Low
    def test_02_tolerance_low(self):
        self.check(
            {"level": "low", "limited_by": "tolerance"}, tolerance="low"
        )

    # Frame 3 <error>. Tolerance: Unknown
    def test_03_tolerance_unknown(self):
        self.check_error("Tolerance must be", tolerance="some")

    # Frame 4 <single>. Capacity: Medium
    def test_04_capacity_medium(self):
        self.check(
            {"level": "medium", "limited_by": "capacity"}, capacity="medium"
        )

    # Frame 5 <single>. Capacity: Low
    def test_05_capacity_low(self):
        self.check({"level": "low", "limited_by": "capacity"}, capacity="low")

    # Frame 6 <error>. Capacity: Unknown
    def test_06_capacity_unknown(self):
        self.check_error("Capacity must be", capacity="some")

    # Frame 7 <single>. Experience: Intermediate
    def test_07_experience_intermediate(self):
        self.check(
            {"level": "high", "limited_by": "both"}, experience="intermediate"
        )

    # Frame 8 <single>. Experience: Beginner
    def test_08_experience_beginner(self):
        self.check(
            {"level": "medium", "limited_by": "experience"},
            experience="beginner",
        )

    # Frame 9 <error>. Experience: Unknown
    def test_09_experience_unknown(self):
        self.check_error("Invalid investment", experience="novice")

    # Frame 10 <single>. Answers agree: No
    def test_10_answers_agree_no(self):
        self.check(
            {"level": "medium", "limited_by": "answers"}, consistent=False
        )

    # Frame 11 <error>. Answers agree: Not true or false
    def test_11_answers_agree_not_true_or_false(self):
        self.check_error("Consistent must be", consistent=None)

    # Frame 12. First choice of every category
    def test_12_all_first_choices(self):
        self.check({"level": "high", "limited_by": "both"})


if __name__ == "__main__":
    unittest.main()
