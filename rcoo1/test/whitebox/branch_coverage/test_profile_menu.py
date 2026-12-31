"""Investor profile menu: branch coverage.

Tool: unittest, with input and print replaced by unittest.mock.
Together the tests take every branch of profile_menu.py.
"""

import unittest
from unittest.mock import patch

from investment_assistant import profile_menu
from investment_assistant.profile_menu import ProfileMenu


class ProfileMenuBranches(unittest.TestCase):

    def setUp(self):
        self.menu = ProfileMenu()

    def run_with(self, action, *answers):
        """Run a menu action with typed answers and return what it prints."""
        with (patch("builtins.input", side_effect=answers),
              patch("builtins.print") as output):
            action()
        return "\n".join(str(call.args[0]) for call in
                         output.call_args_list if call.args)

    def create_profile(self, experience="beginner"):
        self.run_with(self.menu.create, "Alex", "30", "36000", "2000",
                      "20000", experience)

    def test_open_menu(self):
        text = self.run_with(profile_menu.open_menu, "0")
        self.assertIn("1. Create investor profile", text)

    def test_create_and_view(self):
        self.create_profile()
        text = self.run_with(self.menu.view)
        self.assertIn("Name: Alex", text)
        self.assertIn("Savings: £20,000.00", text)

    def test_view_without_profile(self):
        with self.assertRaisesRegex(ValueError, "Create an investor"):
            self.menu.view()

    def test_questionnaire(self):
        text = self.run_with(self.menu.answer_questions, *"44444")
        self.assertIn("Risk tolerance: high", text)
        self.assertNotIn("disagree", text)

    def test_questionnaire_warns_about_opposite_answers(self):
        text = self.run_with(self.menu.answer_questions, *"14222")
        self.assertIn("disagree", text)

    def test_capacity(self):
        self.create_profile()
        text = self.run_with(self.menu.show_capacity, "0", "4")
        self.assertIn("Capacity for loss: low", text)
        self.assertIn("cover 10.0 months", text)

    def test_capacity_without_expenses(self):
        self.run_with(self.menu.create, "Alex", "30", "36000", "0",
                      "20000", "beginner")
        text = self.run_with(self.menu.show_capacity, "0", "10")
        self.assertIn("You have no expenses to cover.", text)
        self.assertNotIn("inf", text)

    def test_final_risk(self):
        """The lower level is shown with the reason for it."""
        self.create_profile("advanced")
        self.run_with(self.menu.answer_questions, *"44444")
        self.run_with(self.menu.show_capacity, "0", "4")
        text = self.run_with(self.menu.show_risk)
        self.assertIn("Final risk profile: low", text)
        self.assertIn("This is the most risk you can afford.", text)

    def test_final_risk_for_a_beginner(self):
        self.create_profile()
        self.run_with(self.menu.answer_questions, *"44444")
        self.run_with(self.menu.show_capacity, "0", "10")
        text = self.run_with(self.menu.show_risk)
        self.assertIn("Final risk profile: medium", text)
        self.assertIn("because you are a beginner", text)

    def test_final_risk_says_what_is_missing(self):
        with self.assertRaisesRegex(ValueError, "Create an investor"):
            self.menu.show_risk()
        self.create_profile()
        with self.assertRaisesRegex(ValueError, "questionnaire first"):
            self.menu.show_risk()
        self.run_with(self.menu.answer_questions, *"22222")
        with self.assertRaisesRegex(ValueError, "capacity for loss first"):
            self.menu.show_risk()

    def test_new_profile_needs_capacity_checked_again(self):
        self.create_profile()
        self.run_with(self.menu.answer_questions, *"22222")
        self.run_with(self.menu.show_capacity, "0", "10")
        self.assertEqual(self.menu.final_risk()["level"], "medium")
        self.create_profile()
        with self.assertRaisesRegex(ValueError, "capacity for loss first"):
            self.menu.final_risk()

    def test_every_reason_is_explained(self):
        self.assertEqual(set(profile_menu.RISK_REASONS), {
            "tolerance", "capacity", "both", "experience", "answers"})

    def test_pin_option(self):
        """RHEMA-05: The menu opens the PIN prompts."""
        with patch.object(profile_menu.pin_menu, "set_pin") as set_pin:
            self.run_with(self.menu.open, "6", "0")
        set_pin.assert_called_once_with()

    # RHEMA-06: updating the profile

    def test_update_each_detail(self):
        self.create_profile()
        for choice, value in enumerate(
                ("Sam", "31", "40000", "1900", "9000", "advanced"), start=1):
            text = self.run_with(self.menu.update, str(choice), value)
            self.assertIn("Investor profile updated.", text)
        text = self.run_with(self.menu.view)
        for detail in ("Sam", "31", "£40,000.00", "£1,900.00", "£9,000.00",
                       "advanced"):
            self.assertIn(detail, text)

    def test_update_says_which_advice_to_check(self):
        self.create_profile()
        text = self.run_with(self.menu.update, "2", "31")
        self.assertNotIn("Check your capacity", text)
        self.assertNotIn("See your final risk", text)
        text = self.run_with(self.menu.update, "5", "9000")
        self.assertIn("Check your capacity", text)
        text = self.run_with(self.menu.update, "6", "advanced")
        self.assertIn("See your final risk", text)

    def test_final_risk_never_uses_old_money(self):
        self.create_profile()
        self.run_with(self.menu.answer_questions, *"22222")
        self.run_with(self.menu.show_capacity, "0", "10")
        self.run_with(self.menu.update, "2", "31")
        self.assertEqual(self.menu.final_risk()["level"], "medium")
        self.run_with(self.menu.update, "5", "100")
        with self.assertRaisesRegex(ValueError, "capacity for loss first"):
            self.menu.final_risk()

    def test_update_choice_not_listed(self):
        self.create_profile()
        for choice in ("0", "7"):
            with self.assertRaisesRegex(ValueError, "number from the list"):
                self.run_with(self.menu.update, choice)

    def test_failed_update_keeps_the_profile(self):
        self.create_profile()
        before = self.menu.profile()
        with self.assertRaisesRegex(ValueError, "Age must be between"):
            self.run_with(self.menu.update, "2", "12")
        self.assertIs(self.menu.profile(), before)

    def test_update_without_profile(self):
        with self.assertRaisesRegex(ValueError, "Create an investor"):
            self.menu.update()

    # RHEMA-07: financial goals

    def test_goals_are_added_and_shown_in_order(self):
        text = self.run_with(self.menu.add_goal, "Car", "3000", "500", "2",
                             " LOW ")
        self.assertEqual(text, "Goal added. Still to save: £2,500.00")
        self.run_with(self.menu.add_goal, "House", "20000", "0", "5", "high")
        text = self.run_with(self.menu.view_goals)
        self.assertIn("1. House (high priority)", text)
        self.assertIn("2. Car (low priority)", text)
        self.assertIn("Saved £500.00 of £3,000.00", text)
        self.assertIn("Years left: 2", text)

    def test_rejected_goal_is_not_added(self):
        with self.assertRaisesRegex(ValueError, "Priority must be"):
            self.run_with(self.menu.add_goal, "Car", "3000", "0", "2", "top")
        self.assertEqual(self.menu.user["goals"], [])

    def test_view_without_goals(self):
        with self.assertRaisesRegex(ValueError, "Add a financial goal"):
            self.menu.view_goals()

    # RHEMA-08: financial goal feasibility

    def test_goal_on_track(self):
        self.create_profile()
        self.add_house("5")
        text = self.run_with(self.menu.check_goal, "1", "200", "0")
        self.assertIn("House: on track", text)
        self.assertIn("Estimated value at the deadline: £12,000.00", text)
        self.assertIn("Saving needed: £200.00 a month", text)

    def test_goal_that_needs_a_later_deadline(self):
        self.create_profile()
        self.add_house("1", "24000")
        text = self.run_with(self.menu.check_goal, "1", "200", "5")
        self.assertIn("House: extend deadline", text)
        self.assertIn("Saving all you can afford would take", text)
        self.assertIn("safer in savings", text)

    def test_goal_that_is_unrealistic(self):
        self.run_with(self.menu.create, "Alex", "30", "12000", "1500",
                      "5000", "beginner")
        self.add_house("5")
        text = self.run_with(self.menu.check_goal, "1", "0", "0")
        self.assertIn("You can afford to save up to £0.00 a month.", text)
        self.assertIn("House: unrealistic", text)
        self.assertIn("Try a lower target", text)

    def test_check_a_goal_that_is_not_listed(self):
        self.create_profile()
        self.add_house("5")
        for choice in ("0", "2"):
            with self.assertRaisesRegex(ValueError, "number from the list"):
                self.run_with(self.menu.check_goal, choice)

    def test_check_goal_without_goals(self):
        self.create_profile()
        with self.assertRaisesRegex(ValueError, "Add a financial goal"):
            self.menu.check_goal()

    def add_house(self, years, target="12000"):
        """Add a goal with nothing saved."""
        self.run_with(
            self.menu.add_goal, "House", target, "0", years, "high")

    # RHEMA-09: investment readiness

    def test_ready_to_invest(self):
        self.create_profile()
        text = self.run_with(self.menu.show_readiness, "0", "5000", "10")
        self.assertIn("Investment readiness: ready", text)
        self.assertIn("Savings above a 6 month safety net: £8,000.00", text)
        self.assertNotIn("Fix first", text)

    def test_not_ready_to_invest(self):
        self.create_profile()
        text = self.run_with(self.menu.show_readiness, "500", "10000", "10")
        self.assertIn("Investment readiness: not ready", text)
        self.assertIn("Fix first: Pay off your high-interest debt", text)
        self.assertIn("Think about: Keeping 6 months", text)

    def test_readiness_counts_the_goals(self):
        self.create_profile()
        self.run_with(self.menu.add_goal, "Car", "9000", "8000", "2", "high")
        text = self.run_with(self.menu.show_readiness, "0", "1000", "10")
        self.assertIn("Investment readiness: nearly ready", text)
        self.assertIn("Savings above a 6 month safety net: £0.00", text)

    def test_readiness_without_profile(self):
        with self.assertRaisesRegex(ValueError, "Create an investor"):
            self.menu.show_readiness()


if __name__ == "__main__":
    unittest.main()
