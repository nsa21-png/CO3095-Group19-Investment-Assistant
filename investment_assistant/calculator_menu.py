"""Text menu for the investment calculators."""

from investment_assistant import menu
from investment_assistant.calculators import (
    MAX_YEARS, calculate_returns, fee_impact, project_growth)


def open_menu():
    """Show the investment calculators."""
    menu.run_menu("Investment calculators", [
        ("Project investment growth", show_growth),
        ("See how fees reduce returns", show_fee_impact),
        ("Calculate returns after inflation", show_returns),
    ])


def show_growth():
    """NED-01: Ask for the details and show the projected growth."""
    lump_sum = menu.read_number("Lump sum today (£): ")
    monthly = menu.read_number("Monthly contribution (£): ")
    rate = menu.read_number("Expected yearly growth (%): ")
    years = menu.read_number("Number of years: ", int)
    at_start = input("Pay in at the start of each month? (y/n): ")
    result = project_growth(
        lump_sum, monthly, rate, years, at_start.strip().lower() == "y")
    print(f"\nFinal value: £{result['final_value']:,.2f}")
    print(f"Total paid in: £{result['total_paid_in']:,.2f}")
    print(f"Growth: £{result['growth']:,.2f} ({result['outcome']})")


def show_fee_impact():
    """NED-02: Ask for the details and show what the fees cost."""
    result = fee_impact(
        menu.read_number("Lump sum today (£): "),
        menu.read_number("Monthly contribution (£): "),
        menu.read_number("Expected yearly growth before fees (%): "),
        menu.read_number("Number of years: ", int),
        menu.read_number("Your yearly fee (%): "),
        menu.read_number("Yearly fee to compare (%): "))
    print(f"\nValue without fees: £{result['value_without_fees']:,.2f}")
    print(f"Value with your fee: £{result['value_with_fee']:,.2f}")
    print(f"Value with the other fee: £{result['value_with_other_fee']:,.2f}")
    print(f"Your fee costs: £{result['fee_cost']:,.2f} "
          f"({result['cost_percent']}%, {result['impact']} impact)")
    if result["cheaper_option"] == "same":
        print("Both fees are the same.")
    else:
        names = {"current": "yours", "other": "the other"}
        print(f"The cheaper fee is {names[result['cheaper_option']]}, "
              f"by £{result['saving']:,.2f}.")


def show_returns():
    """NED-03: Ask for the details and show the returns."""
    amount = menu.read_number("Amount invested (£): ")
    years = menu.read_number("Number of years held: ", int)
    if years > MAX_YEARS:
        raise ValueError("Enter values for 1 to 60 years.")
    values = [menu.read_number(f"Value at the end of year {year} (£): ")
              for year in range(1, years + 1)]
    inflation = menu.read_number("Average yearly inflation (%): ")
    result = calculate_returns(amount, values, inflation)
    print(f"\nTotal return: {result['total_return']}%")
    print(f"Yearly return: {result['annualised_return']}%")
    print(f"Yearly return after inflation: "
          f"{result['real_annualised_return']}% ({result['outcome']})")
