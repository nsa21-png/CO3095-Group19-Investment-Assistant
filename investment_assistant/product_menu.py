"""Product menus. The sample catalogue and saved choices last one session."""

import re
from decimal import Decimal

from investment_assistant import menu, portfolio_menu, profile_menu
from investment_assistant.portfolio import portfolio_performance
from investment_assistant.products import catalogue_search, price_alerts
from investment_assistant.products import product_recommendations
from investment_assistant.products import recommended_asset_mix, watchlist
from investment_assistant.products import portfolio_risk_sustainability
from investment_assistant.products import risk_measures


def read_price(prompt, default=None):
    """Read pounds without passing the user's input through a float."""
    text = input(prompt).strip()
    if not text:
        return default
    text = text.removeprefix("£").strip()
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]{1,2})?", text):
        raise ValueError("Enter pounds and pence, for example 9.99.")
    return Decimal(text)


class ProductMenu:
    """Keep one catalogue for search, saved products and alert checks."""

    def __init__(self):
        self.catalogue = {
            "FND": dict(name="Oak Growth", kind="fund", price=Decimal("9.99")),
            "SHR": dict(name="River Energy", kind="share", price=25),
            "BND": dict(name="City Bond", kind="bond", price=100),
        }
        self.saved = []
        self.rules = []

    def show(self, codes):
        print("Demo prices in pounds for this session")
        for code in codes:
            item = self.catalogue[code]
            print(f"{code}  {item['name']} ({item['kind']})  "
                  f"£{item['price']:.2f}")

    def search(self):
        print("Press Enter to skip any filter.")
        text = input("Name or code: ")
        kind = input("Type (fund/share/bond): ").strip().lower() or None
        low = read_price("Minimum price: ", 0)
        high = read_price("Maximum price: ")
        results = catalogue_search(self.catalogue, text, kind, low, high)
        if results:
            self.show(results)
        else:
            print("No products match those filters.")

    def open_watchlist(self):
        self.show(self.catalogue)
        menu.run_menu("Watchlist", [
            ("View", lambda: self.change_saved("view")),
            ("Add", lambda: self.change_saved("add")),
            ("Remove", lambda: self.change_saved("remove")),
            ("Clear", lambda: self.change_saved("clear")),
            ("Recommended asset mix", self.show_mix),
            ("Product recommendations", self.show_picks),
        ])

    def show_mix(self):
        """Preview an illustrative split using a risk profile level."""
        print("Classroom example only. These are fictional allocations.")
        level = profile_menu.PROFILE_MENU.final_risk()["level"]
        budget = read_price("Budget in pounds (Enter for percentages): ", ())
        mix = recommended_asset_mix(level, budget)
        print(f"Example mix for {mix['level']} risk")
        for kind, percent in mix["percentages"].items():
            amount = ""
            if budget != ():
                pounds, pennies = divmod(mix["pence"][kind], 100)
                amount = f"  £{pounds:,}.{pennies:02d}"
            print(f"{kind.title()}s  {percent}%{amount}")

    def show_picks(self):
        """Display example products for a funded mix."""
        print("Demo products chosen by budget fit. Whole units only.")
        level = profile_menu.PROFILE_MENU.final_risk()["level"]
        amount = read_price("Budget in pounds: ")
        mix = recommended_asset_mix(level, amount)
        picks = product_recommendations(self.catalogue, mix)
        for kind, choice in picks.items():
            code = choice["code"]
            if code is None:
                description = "No whole unit fits"
            else:
                name = self.catalogue[code]["name"]
                description = f"{name} ({code}) x {choice['units']}"
            pounds, pennies = divmod(choice["left_pence"], 100)
            print(f"{kind.title()}  {description}  "
                  f"£{pounds:,}.{pennies:02d} left")

    def change_saved(self, action):
        code = None
        if action in ("add", "remove"):
            code = input("Product code: ").strip().upper()
        self.saved = watchlist(self.catalogue, self.saved, action, code)
        if self.saved:
            print("Your watchlist")
            self.show(self.saved)
        else:
            print("Your watchlist is empty.")

    def open_alerts(self):
        self.show(self.catalogue)
        print("Alerts use demo prices. Change a price here to test a rule.")
        menu.run_menu("Price alerts", [
            ("Set an alert", self.add_rule),
            ("Check alerts", self.check_rules),
            ("Change a demo price and check", self.update_price),
            ("Remove an alert", self.remove_rule),
            ("Risk measures for a product or portfolio", self.show_risk),
            ("Portfolio risk suitability", self.show_suitability),
        ])

    def add_rule(self):
        code = input("Product code: ").strip().upper()
        direction = input("Up (at or above) or down (at or below): ")
        target = read_price("Target price: ")
        rule = (code, direction.strip().lower(), target)
        # Validate before changing the saved list, even for pending alerts.
        price_alerts(self.catalogue, [rule])
        if rule in self.rules:
            print("This alert is already saved.")
        else:
            self.rules.append(rule)
        self.check_rules()

    def check_rules(self):
        if not self.rules:
            print("No alerts saved.")
            return
        triggered = set(price_alerts(self.catalogue, self.rules))
        for number, rule in enumerate(self.rules, 1):
            code, direction, level = rule
            status = "TRIGGERED" if rule in triggered else "Waiting"
            price = self.catalogue[code]["price"]
            print(f"{number}. {code} {direction} to £{level:.2f} "
                  f"(now £{price:.2f}) - {status}")

    def update_price(self):
        code = input("Product code: ").strip().upper()
        if code not in self.catalogue:
            raise ValueError("Unknown product")
        amount = read_price("New demo price: ")
        if amount is None:
            raise ValueError("Enter a price.")
        self.catalogue[code]["price"] = amount
        self.check_rules()

    def remove_rule(self):
        self.check_rules()
        if self.rules:
            number = menu.read_number("Alert number: ", int)
            if not 1 <= number <= len(self.rules):
                raise ValueError("Unknown alert number")
            self.rules.pop(number - 1)
            print("Alert removed.")

    @staticmethod
    def show_risk():
        """Read a series of product prices or total portfolio values."""
        print("Enter values in pounds at equal intervals, oldest first.")
        print("For portfolios, use a period without deposits or withdrawals.")
        text = input("Prices or portfolio totals separated by spaces: ")
        parts = [item.removeprefix("£") for item in text.split()]
        if not all(re.fullmatch(r"[0-9]+(?:\.[0-9]{1,2})?", s) for s in parts):
            raise ValueError("Use pounds and pence, for example 100 90 99.")
        result = risk_measures([Decimal(item) for item in parts])
        print(f"Falling periods  {result['down_periods']} "
              f"out of {result['periods']}")
        if result["periods"] == 1:
            print("Only one return. Enter more values to compare periods.")
        print(f"Volatility per period  {result['volatility_pct']:.2f}%")
        print("Volatility shows how much returns varied around their average.")
        print(f"Largest drop from a peak  {result['max_drawdown_pct']:.2f}%")
        print(f"Worst period return  {result['worst_return_pct']:.2f}%")

    @staticmethod
    def show_suitability():
        """Compare a saved portfolio with the assessed investor profile."""
        level = profile_menu.PROFILE_MENU.final_risk()["level"]
        portfolio = portfolio_menu.PORTFOLIO_MENU.choose()
        code, report = portfolio_performance(portfolio)
        if code != "OK":
            raise ValueError("Choose a portfolio with holdings.")
        if report["unpriced"]:
            raise ValueError("Set current prices for all holdings first.")
        holdings = [
            (row["asset_type"], row["value"]) for row in report["rows"]
        ]
        result = portfolio_risk_sustainability(holdings, level)
        print("Illustrative allocation risk score (not investment advice).")
        print(f"Risk profile: {result['level']}")
        print(f"Portfolio score: {result['score']:.2f}; "
              f"limit: {result['limit']}")
        message = "Within profile" if result["suitable"] else (
            "Above profile risk limit"
        )
        print(message)
