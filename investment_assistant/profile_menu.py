"""Text menu for the investor profile and risk questionnaire."""

from investment_assistant import menu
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


PROFILE_MENU = ProfileMenu()


def open_menu():
    """Show the investor profile menu."""
    PROFILE_MENU.open()
