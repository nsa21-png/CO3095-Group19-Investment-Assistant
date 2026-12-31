"""RHEMA-02 score_tolerance: condition testing.

Each part of a compound condition is made true and false. Names say which
part is being tested.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_tolerance import score_tolerance
from rcoo1.test.function_checks import FunctionTestCase


class ScoreToleranceConditions(FunctionTestCase):

    function = staticmethod(score_tolerance)
    seed = {"answers": [2, 2, 2, 2, 2]}

    def test_01_below_1_true(self):
        self.check_error("Answer 1", answers=[-1, 2, 2, 2, 2])

    def test_02_below_1_false_and_above_4_true(self):
        self.check_error("Answer 1", answers=[6, 2, 2, 2, 2])

    def test_03_both_false(self):
        self.check({"score": 10, "level": "medium", "consistent": True})

    def test_04_first_pair_both_parts_match(self):
        self.check(
            {"score": 11, "level": "medium", "consistent": False},
            answers=[1, 4, 2, 2, 2],
        )

    def test_05_first_pair_only_fall_matches(self):
        self.check(
            {"score": 10, "level": "medium", "consistent": True},
            answers=[1, 3, 2, 2, 2],
        )

    def test_06_first_pair_only_growth_matches(self):
        self.check(
            {"score": 12, "level": "medium", "consistent": True},
            answers=[2, 4, 2, 2, 2],
        )

    def test_07_second_pair_both_parts_match(self):
        self.check(
            {"score": 11, "level": "medium", "consistent": False},
            answers=[4, 1, 2, 2, 2],
        )

    def test_08_second_pair_only_fall_matches(self):
        self.check(
            {"score": 12, "level": "medium", "consistent": True},
            answers=[4, 2, 2, 2, 2],
        )

    def test_09_second_pair_only_growth_matches(self):
        self.check(
            {"score": 10, "level": "medium", "consistent": True},
            answers=[3, 1, 2, 2, 2],
        )


if __name__ == "__main__":
    unittest.main()
