"""Text menu for the investor profile, risk questionnaire and capacity."""

from investment_assistant import menu
from investment_assistant.loss_capacity import assess_capacity
from investment_assistant.profiles import create_profile
from investment_assistant.risk_tolerance import QUESTIONS, score_tolerance


class ProfileMenu:
    """Menu actions, keeping the answers until the program closes."""

    def __init__(self):
        self.user = {"profile": None, "tolerance": None}

    def open(self):
        """Show the investor profile menu."""
        menu.run_menu("Investor profile", [
            ("Create investor profile", self.create),
            ("View investor profile", self.view),
            ("Answer the risk questionnaire", self.answer_questions),
            ("Check my capacity for loss", self.show_capacity),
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
        print(f"\nCapacity for loss: {capacity['level']}")
        if profile.monthly_expenses == 0:
            print("You have no expenses to cover.")
        else:
            print(f"Your savings cover {capacity['months_covered']} months "
                  "of expenses.")


PROFILE_MENU = ProfileMenu()


def open_menu():
    """Show the investor profile menu."""
    PROFILE_MENU.open()
