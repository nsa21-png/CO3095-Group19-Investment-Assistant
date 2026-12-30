"""Branch coverage. Tool: unittest.

Cover both exits of each guard and both loops.
"""

import unittest

from investment_assistant.products import recommended_asset_mix as run


class TestMixBranches(unittest.TestCase):
    def test_level_source_and_rejection_paths(self):
        valid = {"level": "  MeDIum ", "consistent": True}
        self.assertEqual(run(valid)["level"], "medium")
        for profile in ({"level": "low", "consistent": False}, {}, 5, "none"):
            with self.subTest(profile=profile), self.assertRaises(ValueError):
                run(profile)

    def test_scalar_sequence_and_invalid_amounts(self):
        for data in ("5", [True], [-3.00], [0.005], [0]):
            with self.subTest(data=data), self.assertRaises(ValueError):
                run("low", data)
        self.assertEqual(run("low", 1)["pence"],
                         {"bond": 70, "fund": 25, "share": 5})
        self.assertEqual(run("high", [1, 3])["pence"],
                         {"bond": 60, "fund": 140, "share": 200})

    def test_no_budget_or_spare_pennies(self):
        self.assertEqual(run("medium")["pence"],
                         {"bond": 0, "fund": 0, "share": 0})
        # £9.99 leaves two pennies. Shares get one and bonds win the tie.
        self.assertEqual(run("medium", 9.99)["pence"],
                         {"bond": 400, "fund": 399, "share": 200})
        self.assertEqual(run("high", 0.01)["pence"],
                         {"bond": 0, "fund": 0, "share": 1})
