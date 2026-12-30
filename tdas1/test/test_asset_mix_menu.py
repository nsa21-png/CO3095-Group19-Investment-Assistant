"""Integration testing. Tool: unittest.

Check the final risk profile through the main menu.
"""

import unittest
from unittest.mock import patch

from investment_assistant import profile_menu
from investment_assistant.loss_capacity import assess_capacity
from investment_assistant.products import recommended_asset_mix
from investment_assistant.profiles import create_profile
from investment_assistant.risk_tolerance import score_tolerance
from tdas1.test.test_product_menu import session


def completed_profile(level, experience="advanced"):
    """Build a completed profile using the same functions as the UI."""
    profile = profile_menu.ProfileMenu()
    profile.user["profile"] = create_profile(
        "Example", 30, 36000, 1000, 10000, experience)
    answers = {"low": [1] * 5, "medium": [3] * 5, "high": [4] * 5}
    profile.user["tolerance"] = score_tolerance(answers[level])
    profile.user["capacity"] = assess_capacity(36000, 1000, 10000, 0, 10)
    return profile


class TestAssetMixMenu(unittest.TestCase):
    def test_show_percentages_without_a_budget(self):
        profile = completed_profile("high")
        with patch.object(profile_menu, "PROFILE_MENU", profile):
            output = session("3", "5", "", "0", "0")
        self.assertIn("5. Recommended asset mix", output)
        self.assertIn("Bonds  15%\nFunds  35%\nShares  50%\n", output)

    def test_budget_and_return_to_watchlist(self):
        profile = completed_profile("medium")
        with patch.object(profile_menu, "PROFILE_MENU", profile):
            output = session("3", "2", "FND", "5", "£9.99", "1", "0", "0")
        self.assertIn("Bonds  40%  £4.00", output)
        self.assertIn("Funds  40%  £3.99", output)
        self.assertIn("Shares  20%  £2.00", output)
        self.assertEqual(output.count("Your watchlist\n"), 2)

    def test_recover_from_invalid_budget(self):
        profile = completed_profile("low")
        with patch.object(profile_menu, "PROFILE_MENU", profile):
            output = session("3", "5", "-1", "5", "0", "5", "100", "0", "0")
        self.assertEqual(output.count("Please check your answers"), 2)
        self.assertIn("Bonds  70%  £70.00", output)

    def test_missing_profile_or_required_checks(self):
        cases = (
            ("profile", "Create an investor profile first."),
            ("tolerance", "Answer the risk questionnaire first."),
            ("capacity", "Check your capacity for loss first."),
        )
        for missing, message in cases:
            profile = completed_profile("medium")
            profile.user[missing] = None
            with self.subTest(message=message):
                with patch.object(profile_menu, "PROFILE_MENU", profile):
                    output = session("3", "5", "0", "0")
                self.assertIn(message, output)
                self.assertNotIn("Example mix for", output)

    def test_final_risk_from_real_user_flow(self):
        # A short horizon limits a high tolerance to low risk.
        profile = profile_menu.ProfileMenu()
        with patch.object(profile_menu, "PROFILE_MENU", profile):
            output = session("5", "1", "Example", "30", "36000", "1000",
                             "10000", "advanced", "3", "4", "4", "4", "4",
                             "4", "4", "0", "2", "5", "0", "3", "5", "100",
                             "0", "0")
        self.assertIn("Final risk profile: low", output)
        self.assertIn("Bonds  70%  £70.00", output)

    def test_limits_on_high_risk(self):
        beginner = completed_profile("high", experience="beginner")
        conflict = completed_profile("high")
        conflict.user["tolerance"] = score_tolerance([1, 4, 4, 4, 4])
        for profile in (beginner, conflict):
            with self.subTest(risk=profile.final_risk()):
                with patch.object(profile_menu, "PROFILE_MENU", profile):
                    output = session("3", "5", "100", "0", "0")
                self.assertIn("Example mix for medium risk", output)
                self.assertIn("Shares  20%  £20.00", output)
                self.assertNotIn("Example mix for high risk", output)

    def test_risk_module_interfaces(self):
        level = score_tolerance([3, 3, 3, 3, 3])
        capacity = assess_capacity(36000, 1000, 10000, 0, 2)
        self.assertEqual(recommended_asset_mix(level)["level"], "medium")
        self.assertEqual(recommended_asset_mix(capacity)["level"], "low")
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            recommended_asset_mix(score_tolerance([1, 4, 2, 1, 2]))
