"""Start the Financial Investment Assistant."""

from investment_assistant import calculator_menu, menu, profile_menu

# Each section is a title and the function that opens it.
SECTIONS = [
    ("Investment calculators", calculator_menu.open_menu),
    ("Investor profile", profile_menu.open_menu),
]


def main():
    """Show the main menu until the user leaves."""
    menu.run_menu("Financial Investment Assistant", SECTIONS)


if __name__ == "__main__":
    main()
