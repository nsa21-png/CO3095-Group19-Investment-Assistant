"""Text menu for the investor profile, risk and goals."""

from investment_assistant import menu, pin_menu
from investment_assistant.goal_feasibility import goal_feasibility
from investment_assistant.goals import add_goal
from investment_assistant.loss_capacity import assess_capacity
from investment_assistant.profile_updates import update_profile
from investment_assistant.profiles import create_profile
from investment_assistant.readiness import check_readiness
from investment_assistant.risk_profile import final_risk_profile
from investment_assistant.risk_tolerance import QUESTIONS, score_tolerance

# The details that can be updated, in the order they are listed.
DETAILS = [
    ("Name", "name"),
    ("Age", "age"),
    ("Yearly income after tax (£)", "annual_income"),
    ("Monthly expenses (£)", "monthly_expenses"),
    ("Savings (£)", "savings"),
    ("Experience (beginner/intermediate/advanced)", "experience"),
]

# Why the final risk level was chosen.
RISK_REASONS = {
    "tolerance": "This is the most risk you are comfortable with.",
    "capacity": "This is the most risk you can afford.",
    "both": "This suits both your comfort with risk and what you can afford.",
    "experience": "Reduced from high because you are a beginner.",
    "answers": "Reduced from high because two of your answers disagree.",
}


class ProfileMenu:
    """Menu actions, keeping the answers until the program closes."""

    def __init__(self):
        self.user = {"profile": None, "tolerance": None, "capacity": None,
                     "goals": []}

    def open(self):
        """Show the investor profile menu."""
        menu.run_menu("Investor profile", [
            ("Create investor profile", self.create),
            ("View investor profile", self.view),
            ("Answer the risk questionnaire", self.answer_questions),
            ("Check my capacity for loss", self.show_capacity),
            ("See my final risk profile", self.show_risk),
            ("Set or change my PIN", pin_menu.set_pin),
            ("Update investor profile", self.update),
            ("Add a financial goal", self.add_goal),
            ("View my goals", self.view_goals),
            ("Check if a goal is realistic", self.check_goal),
            ("Check if I am ready to invest", self.show_readiness),
        ])

    def profile(self):
        """Return the profile, or explain that one is needed."""
        if self.user["profile"] is None:
            raise ValueError("Create an investor profile first.")
        return self.user["profile"]

    def create(self):
        """RHEMA-01: Ask for the details and create a profile."""
        self.user["profile"] = create_profile(
            input("Name: "),
            menu.read_number("Age: ", int),
            menu.read_number("Yearly income after tax (£): "),
            menu.read_number("Monthly expenses (£): "),
            menu.read_number("Savings (£): "),
            input("Experience (beginner/intermediate/advanced): "))
        # Capacity depends on the profile, so it has to be checked again.
        self.user["capacity"] = None
        print("Investor profile created.")

    def view(self):
        """RHEMA-01: Show the profile."""
        profile = self.profile()
        print(f"\nName: {profile.name}")
        print(f"Age: {profile.age}")
        print(f"Yearly income after tax: £{profile.annual_income:,.2f}")
        print(f"Monthly expenses: £{profile.monthly_expenses:,.2f}")
        print(f"Savings: £{profile.savings:,.2f}")
        print(f"Experience: {profile.experience}")

    def update(self):
        """RHEMA-06: Change one detail and say which advice it affects."""
        profile = self.profile()
        for number, (label, field) in enumerate(DETAILS, start=1):
            print(f"{number}. {label}: {getattr(profile, field)}")
        choice = menu.read_number("Detail to change: ", int)
        if choice < 1 or choice > len(DETAILS):
            raise ValueError("Choose a number from the list.")

        label, field = DETAILS[choice - 1]
        if field in ("name", "experience"):
            value = input(f"New value for {label}: ")
        elif field == "age":
            value = menu.read_number(f"New value for {label}: ", int)
        else:
            value = menu.read_number(f"New value for {label}: ")

        result = update_profile(profile, {field: value})
        self.user["profile"] = result["profile"]
        print("Investor profile updated.")
        if result["check_capacity"]:
            self.user["capacity"] = None
            print("Check your capacity for loss, as your money changed.")
        if result["check_risk"]:
            print("See your final risk profile, as it may have changed.")

    def answer_questions(self):
        """RHEMA-02: Ask the questionnaire and show the tolerance."""
        answers = []
        for question, choices in QUESTIONS:
            print(f"\n{question}")
            for number, choice in enumerate(choices, start=1):
                print(f"{number}. {choice}")
            answers.append(menu.read_number("Your answer: ", int))
        self.user["tolerance"] = score_tolerance(answers)
        print(f"\nRisk tolerance: {self.user['tolerance']['level']}")
        if not self.user["tolerance"]["consistent"]:
            print("Two of your answers disagree, so check them again.")

    def show_capacity(self):
        """RHEMA-03: Show how much loss the investor can afford."""
        profile = self.profile()
        capacity = assess_capacity(
            profile.annual_income, profile.monthly_expenses, profile.savings,
            menu.read_number("Debt, not counting a mortgage (£): "),
            menu.read_number("Years until you need the money: ", int))
        self.user["capacity"] = capacity
        print(f"\nCapacity for loss: {capacity['level']}")
        if profile.monthly_expenses == 0:
            print("You have no expenses to cover.")
        else:
            print(f"Your savings cover {capacity['months_covered']} months "
                  "of expenses.")

    def final_risk(self):
        """RHEMA-04: Return the final risk level and what decided it."""
        profile = self.profile()
        tolerance = self.user["tolerance"]
        capacity = self.user["capacity"]
        if tolerance is None:
            raise ValueError("Answer the risk questionnaire first.")
        if capacity is None:
            raise ValueError("Check your capacity for loss first.")
        return final_risk_profile(
            tolerance["level"], capacity["level"], profile.experience,
            tolerance["consistent"])

    def show_risk(self):
        """RHEMA-04: Show the final risk profile and the reason for it."""
        risk = self.final_risk()
        print(f"\nFinal risk profile: {risk['level']}")
        print(RISK_REASONS[risk["limited_by"]])

    def add_goal(self):
        """RHEMA-07: Ask for a goal and add it to the list."""
        result = add_goal(
            self.user["goals"],
            input("Goal name: "),
            menu.read_number("Amount needed (£): "),
            menu.read_number("Already saved (£): "),
            menu.read_number("Years until the deadline: ", int),
            input("Priority (high/medium/low): ").strip().lower())
        self.user["goals"] = result["goals"]
        print(f"Goal added. Still to save: £{result['remaining']:,.2f}")

    def view_goals(self):
        """RHEMA-07: Show the goals, most important first."""
        if not self.user["goals"]:
            raise ValueError("Add a financial goal first.")
        for number, goal in enumerate(self.user["goals"], start=1):
            print(f"\n{number}. {goal['name']} ({goal['priority']} priority)")
            print(f"   Saved £{goal['saved']:,.2f} of "
                  f"£{goal['target']:,.2f}")
            print(f"   Years left: {goal['years']}")

    def check_goal(self):
        """RHEMA-08: Check one goal and suggest what to change."""
        profile = self.profile()
        self.view_goals()
        choice = menu.read_number("Goal to check: ", int)
        if choice < 1 or choice > len(self.user["goals"]):
            raise ValueError("Choose a number from the list.")
        goal = self.user["goals"][choice - 1]

        spare = profile.annual_income / 12 - profile.monthly_expenses
        affordable = max(0, round(spare, 2))
        print(f"You can afford to save up to £{affordable:,.2f} a month.")
        result = goal_feasibility(
            goal, menu.read_number("Monthly saving (£): "), affordable,
            menu.read_number("Expected yearly growth (%): "))

        print(f"\n{goal['name']}: {result['status']}")
        print(f"Estimated value at the deadline: £{result['projected']:,.2f}")
        print(f"Saving needed: £{result['monthly_needed']:,.2f} a month")
        if result["status"] == "extend deadline":
            print(f"Saving all you can afford would take "
                  f"{result['years_needed']} years.")
        elif result["status"] == "unrealistic":
            print("Try a lower target, as this would take over 50 years.")
        if result["warning"]:
            print(result["warning"])

    def show_readiness(self):
        """RHEMA-09: Show whether the investor is ready to invest."""
        result = check_readiness(
            self.profile(), self.user["goals"],
            menu.read_number("High-interest debt, such as cards (£): "),
            menu.read_number("Amount to invest from your savings (£): "),
            menu.read_number("Years until you need the money: ", int))

        print(f"\nInvestment readiness: {result['status']}")
        for problem in result["problems"]:
            print(f"Fix first: {problem}")
        for warning in result["warnings"]:
            print(f"Think about: {warning}")
        print("Savings above a 6 month safety net: "
              f"£{result['safe_amount']:,.2f}")


PROFILE_MENU = ProfileMenu()


def open_menu():
    """Show the investor profile menu."""
    PROFILE_MENU.open()
