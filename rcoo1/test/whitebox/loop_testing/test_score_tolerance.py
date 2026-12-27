"""RHEMA-02 score_tolerance: loop testing.

The loop runs once per answer. The length check fixes it at five full
runs, so zero runs is only possible when an earlier check stops it.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_tolerance import score_tolerance
from rcoo1.test.function_checks import FunctionTestCase


class ScoreToleranceLoops(FunctionTestCase):

    function = staticmethod(score_tolerance)
    seed = {"answers": [2, 2, 2, 2, 2]}

    def test_01_stops_in_first_iteration(self):
        self.check_error("Answer 1", answers=[9, 2, 2, 2, 2])

    def test_02_stops_in_second_iteration(self):
        self.check_error("Answer 2", answers=[2, 9, 2, 2, 2])

    def test_03_stops_in_fourth_iteration(self):
        self.check_error("Answer 4", answers=[2, 2, 2, 9, 2])

    def test_04_stops_in_last_iteration(self):
        self.check_error("Answer 5", answers=[2, 2, 2, 2, 9])

    def test_05_runs_all_five_times(self):
        self.check(
            {"score": 9, "level": "low", "consistent": True},
            answers=[1, 2, 3, 2, 1],
        )

    def test_06_loop_skipped_when_list_is_empty(self):
        self.check_error("Answer all", answers=[])


if __name__ == "__main__":
    unittest.main()
