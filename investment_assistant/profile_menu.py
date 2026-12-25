from investment_assistant import menu
from investment_assistant.profiles import create_profile

current_profile = None


def create_investor_profile():
    global current_profile

    print("\nCreate Investor Profile")

    name = input("Enter your name: ")
    age = menu.read_number("Enter your age: ", int)
    income = menu.read_number("Annual income (£): ")
    expenses = menu.read_number("Monthly expenses (£): ")
    savings = menu.read_number("Current savings (£): ")
    experience = input("Experience (beginner/intermediate/advanced): ")

    current_profile = create_profile(
        name, age, income, expenses, savings, experience,
    )

    print("Investor profile created successfully!")


def view_profile():
    if current_profile is None:
        print("No investor profile found.")
        return

    print("\nInvestor Profile")
    print("Name:", current_profile.name)
    print("Age:", current_profile.age)
    print("Annual income:", current_profile.annual_income)
    print("Monthly expenses:", current_profile.monthly_expenses)
    print("Savings:", current_profile.savings)
    print("Experience:", current_profile.experience)


def open_menu():
    options = [
        ("Create investor profile", create_investor_profile),
        ("View investor profile", view_profile),
    ]

    menu.run_menu("Investor Profile Menu", options)
