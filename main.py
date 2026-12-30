"""Start the Financial Investment Assistant."""

from investment_assistant import (
    calculator_menu, menu, pin_menu, portfolio_menu, profile_menu)
from investment_assistant.product_menu import ProductMenu

# Each section is a title and the function that opens it.
SECTIONS = [
    ("Investment calculators", calculator_menu.open_menu),
]


def main():
    """Show the main menu until the user leaves."""
    products = ProductMenu()
    menu.run_menu("Financial Investment Assistant", SECTIONS + [
        ("Catalogue search", products.search),
        ("Watchlist", products.open_watchlist),
        ("Price alerts", products.open_alerts),
        ("Investor profile", profile_menu.open_menu),
        ("Portfolios", portfolio_menu.open_menu),
    ])


if __name__ == "__main__":
    if pin_menu.unlock():
        main()
