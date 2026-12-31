"""Integration testing. Tool: unittest.

Check the route from final risk profile to the fictional catalogue.
"""

import unittest
from unittest.mock import patch

from investment_assistant import profile_menu
from tdas1.test.test_asset_mix_menu import completed_profile
from tdas1.test.test_product_menu import session


class TestSuggestionMenu(unittest.TestCase):
    def test_three_examples_and_a_small_budget(self):
        profile = completed_profile("medium")
        with patch.object(profile_menu, "PROFILE_MENU", profile):
            out = session("3", "6", "300", "6", "1", "0", "0")
        self.assertIn("Bond  City Bond (BND) x 1  £20.00 left", out)
        self.assertIn("Fund  Oak Growth (FND) x 12  £0.12 left", out)
        self.assertIn("Share  River Energy (SHR) x 2  £10.00 left", out)
        self.assertEqual(out.count("No whole unit fits"), 3)

    def test_price_change_affects_current_session(self):
        profile = completed_profile("high")
        with patch.object(profile_menu, "PROFILE_MENU", profile):
            out = session("4", "3", "SHR", "50", "0", "3", "6", "100",
                          "0", "0")
        self.assertIn("River Energy (SHR) x 1  £0.00 left", out)

    def test_invalid_budget(self):
        profile = completed_profile("low")
        with patch.object(profile_menu, "PROFILE_MENU", profile):
            out = session("3", "6", "", "6", "0", "0", "0")
        self.assertEqual(out.count("Please check your answers."), 2)

    def test_incomplete_risk_profile(self):
        profile = profile_menu.ProfileMenu()
        with patch.object(profile_menu, "PROFILE_MENU", profile):
            out = session("3", "6", "0", "0")
        self.assertIn("Create an investor profile first.", out)
        self.assertNotIn("No whole unit fits", out)
