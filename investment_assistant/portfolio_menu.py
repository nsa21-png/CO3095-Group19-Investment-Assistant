"""Text menu for portfolios: create, add holdings, record transactions,
set prices, show performance, tax and text reports, check diversification,
balance and trade suggestions, view, save and load."""

from investment_assistant import menu
from investment_assistant.products import diversification_score
from investment_assistant.portfolio import (
    ACCOUNT_TYPES, ASSET_TYPES, DEFAULT_TOLERANCE, MAX_NAME_LENGTH,
    MAX_TOLERANCE, OK, SUPPORTED_CURRENCIES, TRANSACTION_TYPES, add_holding,
    apply_transaction, create_portfolio, detect_imbalance, load_portfolios,
    load_prices_csv, parse_targets_text, portfolio_performance,
    record_dated_transaction, save_portfolios, suggest_rebalancing,
    tax_year_report, update_prices)

DEFAULT_FILE = "portfolios.json"

# Plain words for each result code that the portfolio functions return.
MESSAGES = {
    "NAME_NOT_TEXT": "The name must be text.",
    "NAME_EMPTY": "The name cannot be blank.",
    "NAME_TOO_LONG": f"The name can have at most {MAX_NAME_LENGTH} "
                     "characters.",
    "NAME_INVALID": "A portfolio name in the file is not valid.",
    "ACCOUNT_TYPE_INVALID": "The account type must be "
                            + ", ".join(ACCOUNT_TYPES) + ".",
    "CURRENCY_UNSUPPORTED": "The currency must be "
                            + ", ".join(SUPPORTED_CURRENCIES) + ".",
    "AGE_INVALID": "The age must be a whole number from 0 to 120.",
    "JISA_ADULT": "A JISA is for a holder under 18.",
    "UNDER_18": "This account type needs a holder aged 18 or over.",
    "PORTFOLIO_LIMIT": "You already have the most portfolios allowed.",
    "DUPLICATE_NAME": "You already have a portfolio with that name.",
    "NO_PORTFOLIO": "Choose a portfolio first.",
    "SYMBOL_NOT_TEXT": "The symbol must be text.",
    "SYMBOL_INVALID": "The symbol can have 1 to 12 letters, digits, dots "
                      "or hyphens.",
    "ASSET_TYPE_INVALID": "The asset type must be "
                          + ", ".join(ASSET_TYPES) + ".",
    "CRYPTO_NOT_ALLOWED": "ISA, SIPP and JISA accounts cannot hold crypto.",
    "QUANTITY_INVALID": "The quantity must be a number above zero.",
    "BOND_WHOLE_UNITS": "Bonds must be bought in whole units.",
    "PRICE_INVALID": "The price must be a number above zero.",
    "FX_RATE_MISSING": "Give an exchange rate above zero for that currency.",
    "HOLDING_LIMIT": "This portfolio already has the most holdings allowed.",
    "ASSET_TYPE_CONFLICT": "You already hold that symbol as another type.",
    "PATH_INVALID": "Type a file name.",
    "PORTFOLIOS_INVALID": "The portfolios could not be saved.",
    "TOO_MANY_PORTFOLIOS": "There are more portfolios than are allowed.",
    "PORTFOLIO_INVALID": "A portfolio could not be saved.",
    "NAME_MISMATCH": "A portfolio name does not match its entry.",
    "PATH_IS_DIRECTORY": "That is a folder, not a file.",
    "FOLDER_MISSING": "The folder for that file does not exist.",
    "READ_ONLY": "That file is read only.",
    "WRITE_FAILED": "The file could not be written.",
    "NOT_JSON_FILE": "The file name must end in .json.",
    "NO_FILE": "That file does not exist.",
    "EMPTY_FILE": "That file is empty.",
    "FILE_TOO_LARGE": "That file is too large to load.",
    "NOT_TEXT": "That file is not a text file.",
    "READ_FAILED": "That file could not be read.",
    "CORRUPT_JSON": "That file is not valid JSON.",
    "BAD_FORMAT": "That file is not a saved portfolio file.",
    "VERSION_MISSING": "That file has no version number.",
    "BAD_VERSION": "That file has a version number that is not valid.",
    "NEWER_VERSION": "That file was saved by a newer version of the program.",
    "ENTRY_NOT_OBJECT": "A portfolio in the file is not in the right form.",
    "HOLDINGS_INVALID": "The holdings in the file are not in the right form.",
    "HOLDING_NOT_OBJECT": "A holding in the file is not in the right form.",
    "DUPLICATE_SYMBOL": "A symbol appears twice in one portfolio.",
    "COST_INVALID": "A holding in the file has a cost that is not valid.",
    "TRANSACTION_INVALID": "The transaction is not in the right form.",
    "TYPE_INVALID": "The transaction must be "
                    + ", ".join(TRANSACTION_TYPES) + ".",
    "USE_DEPOSIT": "Cash is added with a deposit, not a buy.",
    "USE_WITHDRAWAL": "Cash is taken out with a withdrawal, not a sale.",
    "NOT_HELD": "This portfolio does not hold that symbol.",
    "INSUFFICIENT_QUANTITY": "You hold fewer units than that.",
    "DIVIDEND_ON_CASH": "Cash does not pay dividends.",
    "AMOUNT_INVALID": "The amount must be a number above zero, "
                      "and at most 1,000,000,000,000.",
    "INSUFFICIENT_CASH": "There is not enough cash for that.",
    "PRICES_INVALID": "No prices were given.",
    "CASH_PRICE_FIXED": "Cash is always worth 1 per unit, so it has no "
                        "price to set.",
    "NOT_CSV_FILE": "The file name must end in .csv.",
    "CSV_NOT_TEXT": "The file could not be read as text.",
    "CSV_EMPTY": "The file has no rows.",
    "CSV_HEADER_INVALID": "The first row must be: symbol,price",
    "CSV_ROW_INVALID": "Each row must be a symbol, a comma and a price.",
    "CSV_NO_PRICES": "The file has a header row but no prices.",
    "TOO_MANY_ROWS": "The file has more than 1,000 prices.",
    "CSV_INVALID": "The file is not valid CSV.",
    "EMPTY_PORTFOLIO": "This portfolio has no holdings yet.",
    "DATE_INVALID": "The date must be a real date written as YYYY-MM-DD, "
                    "from the year 2000 to 2100.",
    "TYPE_NOT_DATED": "Only a sale (sell) or a dividend is given a date. "
                      "Use Record a transaction for the others.",
    "TAX_YEAR_INVALID": "The tax year must be the year it starts in, such "
                        "as 2026, or like 2026/27, from 2000 to 2100.",
    "NO_ACTIVITY": "No sales or dividends are recorded in that tax year.",
    "TARGETS_TEXT_INVALID": "Write the targets like this: "
                            "stock=60, bond=30, cash=10",
    "TARGETS_INVALID": "Give at least one target.",
    "TARGETS_DUPLICATE": "Each asset type can have only one target.",
    "TARGET_TYPE_INVALID": "A target must be for one of these types: "
                           + ", ".join(ASSET_TYPES) + ".",
    "TARGET_VALUE_INVALID": "Each target must be a number from 0 to 100.",
    "TARGETS_SUM_INVALID": "The targets must add up to 100.",
    "TOLERANCE_INVALID": "The allowed gap must be a number from 0 to "
                         f"{MAX_TOLERANCE}.",
    "ZERO_VALUE": "The holdings in this portfolio are worth nothing, so "
                  "there is no split to show.",
    "MIN_TRADE_INVALID": "The smallest trade must be a number from 0 up.",
}


def describe(code, counted="portfolio"):
    """Return plain words for a result code.

    Codes from reading a file can end in a colon and a number, such as
    NAME_EMPTY:2. For a portfolio file the number is the position of the
    portfolio. For a price file (counted="line") it is the line number.
    """
    base, _, number = code.partition(":")
    text = MESSAGES.get(base, f"Something went wrong ({base}).")
    if number and counted == "line":
        text += f" This is on line {number} of the file."
    elif number:
        text += f" This is portfolio {int(number) + 1} in the file."
    return text


def holding_line(holding):
    """Return one line of text for a holding."""
    return (f"  {holding.symbol}  {holding.asset_type}  "
            f"{holding.quantity:,.10g} units at average cost "
            f"{holding.average_cost:,.2f}")


def percent_text(value):
    """Return a percentage with 2 decimal places, or n/a for None."""
    return "n/a" if value is None else f"{value:,.2f}%"


def performance_lines(name, report):
    """Return the lines of text that show a performance report."""
    lines = [f"{name} performance ({report['currency']})",
             f"  {'Symbol':<13}{'Units':>10}{'Price':>11}{'Value':>13}"
             f"{'Gain':>12}{'Gain %':>11}{'Weight':>8}"]
    for row in report["rows"]:
        mark = "" if row["priced"] else "*"
        lines.append(
            f"  {row['symbol'] + mark:<13}{row['quantity']:>10,.10g}"
            f"{row['price']:>11,.2f}{row['value']:>13,.2f}"
            f"{row['gain']:>12,.2f}{percent_text(row['gain_percent']):>11}"
            f"{row['weight']:>7.1f}%")
    lines.append(
        f"Total cost {report['cost']:,.2f}, value {report['value']:,.2f}, "
        f"gain {report['gain']:,.2f} ({percent_text(report['gain_percent'])})")
    if report["best"]:
        lines.append(
            f"Best: {report['best']}. Worst: {report['worst']}.")
    if report["unpriced"]:
        lines.append("* No price set, so valued at cost: "
                     + ", ".join(report["unpriced"]))
    return lines


def tax_report_lines(name, report):
    """Return the lines of text that show a tax-year report."""
    lines = [f"{name} tax year {report['tax_year']} "
             f"({report['start']} to {report['end']}, {report['currency']})"]
    if report["sales"]:
        lines.append(f"  {'Date':<12}{'Symbol':<10}{'Units':>10}"
                     f"{'Proceeds':>13}{'Cost':>13}{'Gain':>12}")
        for row in report["sales"]:
            lines.append(
                f"  {row['date']:<12}{row['symbol']:<10}"
                f"{row['quantity']:>10,.10g}{row['proceeds']:>13,.2f}"
                f"{row['cost']:>13,.2f}{row['gain']:>12,.2f}")
        lines.append(f"Gains {report['gains']:,.2f}, losses "
                     f"{report['losses']:,.2f}, net gain "
                     f"{report['net_gain']:,.2f}")
    else:
        lines.append("No sales in this tax year.")
    if report["dividends"]:
        lines.append(f"  {'Date':<12}{'Symbol':<10}{'Amount':>13}")
        for row in report["dividends"]:
            lines.append(f"  {row['date']:<12}{row['symbol']:<10}"
                         f"{row['amount']:>13,.2f}")
        lines.append(f"Dividends in total {report['dividend_total']:,.2f}")
    else:
        lines.append("No dividends in this tax year.")
    if not report["taxable"]:
        lines.append(f"{report['account_type']} accounts are tax-free in "
                     "this program, so this is for your records only.")
    return lines


def imbalance_lines(name, report):
    """Return the lines of text that show a balance check."""
    lines = [f"{name} balance against targets ({report['currency']}, "
             f"allowed gap {report['tolerance']:g} points)",
             f"  {'Type':<9}{'Value':>13}{'Weight':>9}{'Target':>9}"
             f"{'Gap':>9}  Status"]
    for row in report["rows"]:
        note = "" if row["targeted"] else " (no target)"
        lines.append(
            f"  {row['asset_type']:<9}{row['value']:>13,.2f}"
            f"{row['weight']:>8.2f}%{row['target']:>8.2f}%"
            f"{row['difference']:>+9.2f}  {row['status']}{note}")
    lines.append(f"Total value {report['value']:,.2f}")
    if report["imbalanced"]:
        lines.append("Out of balance: " + ", ".join(
            f"{row['asset_type']} ({row['status']})"
            for row in report["rows"] if row["status"] != "ok"))
    else:
        lines.append("In balance: every type is within the allowed gap.")
    lines.append(f"Largest gap: {report['largest_gap_type']} "
                 f"({report['largest_gap']:.2f} points)")
    if report["unpriced"]:
        lines.append("No price set, so valued at cost: "
                     + ", ".join(report["unpriced"]))
    return lines


def rebalancing_lines(name, report):
    """Return the lines of text that show suggested trades."""
    currency = report["currency"]
    lines = [f"{name} suggested trades ({currency}, total value "
             f"{report['value']:,.2f})"]
    if report["balanced"]:
        lines.append("No trades to suggest. Every type is within the "
                     "allowed gap, or needs a trade smaller than "
                     "the smallest trade.")
    else:
        lines.append(f"  {'Action':<7}{'Type':<9}{'Amount':>13}"
                     f"{'Now':>13}{'Goal':>13}")
        for trade in report["trades"]:
            lines.append(
                f"  {trade['action'].capitalize():<7}"
                f"{trade['asset_type']:<9}{trade['amount']:>13,.2f}"
                f"{trade['current_value']:>13,.2f}"
                f"{trade['target_value']:>13,.2f}")
        lines.append(f"Sell in total {report['sell_total']:,.2f}, "
                     f"buy in total {report['buy_total']:,.2f}")
        if report["net_cash"] > 0:
            lines.append(f"You need {report['net_cash']:,.2f} more cash "
                         "than these sales bring in.")
        elif report["net_cash"] < 0:
            lines.append(f"{-report['net_cash']:,.2f} is left over after "
                         "these trades.")
    if report["unpriced"]:
        lines.append("No price set, so valued at cost: "
                     + ", ".join(report["unpriced"]))
    lines.append("These are suggestions only. Nothing has been changed.")
    return lines


class PortfolioMenu:
    """Menu actions, keeping the portfolios until the program closes."""

    def __init__(self):
        self.portfolios = {}

    def open(self):
        """Show the portfolio menu."""
        menu.run_menu("Portfolios", [
            ("Create a portfolio", self.create),
            ("Add a holding", self.add),
            ("View my portfolios", self.view),
            ("Save portfolios to a file", self.save),
            ("Load portfolios from a file", self.load),
            ("Record a transaction", self.record),
            ("Set prices by hand", self.set_prices),
            ("Load prices from a CSV file", self.load_prices),
            ("Show performance", self.performance),
            ("Record a sale or dividend with a date", self.record_dated),
            ("Show a tax-year report", self.tax_report),
            ("Diversification score", self.diversification),
            ("Portfolio text report", self.text_report),
            ("Check the balance against targets", self.imbalance),
            ("Suggest trades to rebalance", self.rebalance),
        ])

    def find(self, name):
        """Return the portfolio with this name, or explain that none is."""
        wanted = name.strip().lower()
        for portfolio in self.portfolios.values():
            if portfolio.name.lower() == wanted:
                return portfolio
        raise ValueError(f"There is no portfolio called '{name.strip()}'.")

    def create(self):
        """PIERCY-01: Ask for the details and create a portfolio."""
        name = input("Portfolio name: ")
        account_type = input(
            f"Account type ({', '.join(ACCOUNT_TYPES)}): ").strip().upper()
        currency = input(
            f"Base currency ({', '.join(SUPPORTED_CURRENCIES)}): "
        ).strip().upper()
        age = menu.read_number("Age of the account holder: ", int)
        code, portfolio = create_portfolio(
            self.portfolios, name, account_type, currency, age)
        if code != OK:
            print(describe(code))
            return
        print(f"Created {portfolio.account_type} portfolio "
              f"{portfolio.name} in {portfolio.base_currency}.")

    def add(self):
        """PIERCY-02: Ask for the details and add a holding."""
        if not self.portfolios:
            raise ValueError("Create a portfolio first.")
        print("Your portfolios: " + ", ".join(self.portfolios))
        portfolio = self.find(input("Portfolio name: "))
        symbol = input("Symbol, for example VUSA: ")
        asset_type = input(
            f"Asset type ({', '.join(ASSET_TYPES)}): ").strip().lower()
        quantity = menu.read_number("Quantity: ")
        price = menu.read_number("Price per unit: ")
        currency = input(
            f"Currency of the price (Enter for {portfolio.base_currency}): "
        ).strip().upper() or portfolio.base_currency
        fx_rate = None
        if (currency in SUPPORTED_CURRENCIES
                and currency != portfolio.base_currency):
            fx_rate = menu.read_number(
                f"How many {portfolio.base_currency} is 1 {currency} worth? ")
        code, holding = add_holding(
            portfolio, symbol, asset_type, quantity, price, currency, fx_rate)
        if code != OK:
            print(describe(code))
            return
        print(f"Added to {portfolio.name}:")
        print(holding_line(holding))

    def record(self):
        """PIERCY-04: Record a buy, sell, dividend, deposit or withdrawal."""
        if not self.portfolios:
            raise ValueError("Create a portfolio first.")
        print("Your portfolios: " + ", ".join(self.portfolios))
        portfolio = self.find(input("Portfolio name: "))
        kind = input(
            f"Transaction ({', '.join(TRANSACTION_TYPES)}): "
        ).strip().lower()
        transaction = {"type": kind}
        if kind in ("buy", "sell", "dividend"):
            transaction["symbol"] = input("Symbol, for example VUSA: ")
        if kind == "buy":
            transaction["asset_type"] = input(
                f"Asset type ({', '.join(ASSET_TYPES)}): ").strip().lower()
        if kind in ("buy", "sell"):
            transaction["quantity"] = menu.read_number("Quantity: ")
        if kind == "buy":
            transaction["price"] = menu.read_number("Price per unit: ")
            currency = input(
                "Currency of the price "
                f"(Enter for {portfolio.base_currency}): "
            ).strip().upper() or portfolio.base_currency
            transaction["currency"] = currency
            if (currency in SUPPORTED_CURRENCIES
                    and currency != portfolio.base_currency):
                transaction["fx_rate"] = menu.read_number(
                    f"How many {portfolio.base_currency} "
                    f"is 1 {currency} worth? ")
        if kind in ("dividend", "deposit", "withdrawal"):
            transaction["amount"] = menu.read_number(
                f"Amount in {portfolio.base_currency}: ")
        code, holding = apply_transaction(portfolio, transaction)
        if code != OK:
            print(describe(code))
            return
        print(f"Recorded the {kind} in {portfolio.name}:")
        print(holding_line(holding))

    def choose(self):
        """Show the portfolio names and return the one the user types."""
        if not self.portfolios:
            raise ValueError("Create a portfolio first.")
        print("Your portfolios: " + ", ".join(self.portfolios))
        return self.find(input("Portfolio name: "))

    def set_prices(self):
        """PIERCY-05: Ask for the latest prices and set them."""
        portfolio = self.choose()
        print(f"Latest price per unit, in {portfolio.base_currency}.")
        prices = {}
        while True:
            symbol = input("Symbol (Enter to finish): ")
            if symbol.strip() == "":
                break
            prices[symbol] = menu.read_number(
                f"Latest price of {symbol.strip().upper()}: ")
        if not prices:
            print("No prices were entered.")
            return
        code, count = update_prices(portfolio, prices)
        if code != OK:
            print(describe(code))
            return
        print(f"Set {count} price(s) in {portfolio.name}.")

    def load_prices(self):
        """PIERCY-05: Set prices from a CSV file."""
        portfolio = self.choose()
        print("The file needs the first row 'symbol,price', then one row "
              "for each symbol, such as VUSA,82.50.")
        print("Prices are plain numbers, with no currency sign.")
        path = input("CSV file to load: ").strip()
        code, count = load_prices_csv(portfolio, path)
        if code != OK:
            print(describe(code, "line"))
            return
        if count == 0:
            print(f"The file has no prices for what {portfolio.name} holds.")
            return
        print(f"Set {count} price(s) in {portfolio.name} from {path}.")

    def performance(self):
        """PIERCY-06: Show the value and the gain or loss of a portfolio."""
        portfolio = self.choose()
        code, report = portfolio_performance(portfolio)
        if code != OK:
            print(describe(code))
            return
        print("\n".join(performance_lines(portfolio.name, report)))

    def record_dated(self):
        """PIERCY-07: Record a sale or a dividend with its date."""
        portfolio = self.choose()
        kind = input("Sale or dividend (sell, dividend): ").strip().lower()
        if kind not in ("sell", "dividend"):
            print(describe("TYPE_NOT_DATED"))
            return
        transaction = {"type": kind, "date": input("Date (YYYY-MM-DD): "),
                       "symbol": input("Symbol, for example VUSA: ")}
        if kind == "sell":
            transaction["quantity"] = menu.read_number("Quantity: ")
            transaction["price"] = menu.read_number(
                f"Price per unit it sold for, in {portfolio.base_currency}: ")
        else:
            transaction["amount"] = menu.read_number(
                f"Amount in {portfolio.base_currency}: ")
        code, holding = record_dated_transaction(portfolio, transaction)
        if code != OK:
            print(describe(code))
            return
        print(f"Recorded the {kind} of {transaction['date'].strip()} "
              f"in {portfolio.name}:")
        print(holding_line(holding))

    def tax_report(self):
        """PIERCY-07: Show the sales and dividends of a tax year."""
        portfolio = self.choose()
        year = input("Tax year, such as 2026/27 (starts on 6 April 2026): ")
        code, report = tax_year_report(portfolio, year)
        if code != OK:
            print(describe(code))
            return
        print("\n".join(tax_report_lines(portfolio.name, report)))

    def diversification(self):
        """Score the holdings and prices from the performance screen."""
        portfolio = self.choose()
        code, report = portfolio_performance(portfolio)
        if code != OK:
            raise ValueError(describe(code))
        result = diversification_score(report["rows"])
        print(f"Diversification score for {portfolio.name}  "
              f"{result['score']:.2f}/100")
        print(f"Symbols with positive value  {result['symbols']}")
        print(f"Largest holding  {result['largest_symbol']}  "
              f"{result['largest_pct']:.2f}%")
        if result["concentrated"]:
            print("Concentration warning. One symbol exceeds half the value "
                  "before rounding.")
        else:
            print("No single symbol holds more than half the value.")
        if report["unpriced"]:
            print("Valued at cost: " + ", ".join(report["unpriced"]))
        print("Higher scores mean a wider spread of value across symbols.")

    def text_report(self):
        """DAVID-09: Display and optionally save a portfolio report."""
        from investment_assistant.products import portfolio_text_report

        portfolio = self.choose()
        print(portfolio_text_report(portfolio))

        path = input(
            "Save as .txt file (Enter to skip): "
        ).strip()

        if not path:
            return

        try:
            portfolio_text_report(portfolio, path)
        except ValueError as error:
            print(error)
            return

        print(f"Report saved to {path}.")

    def imbalance(self):
        """PIERCY-08: Compare the split by asset type with target weights."""
        portfolio = self.choose()
        text = input("Targets in percent, such as stock=60, bond=30, "
                     "cash=10: ")
        code, targets = parse_targets_text(text)
        if code != OK:
            print(describe(code))
            return
        tolerance = menu.read_number(
            "Allowed gap in percentage points "
            f"(for example {DEFAULT_TOLERANCE}): ")
        code, report = detect_imbalance(portfolio, targets, tolerance)
        if code != OK:
            print(describe(code))
            return
        print("\n".join(imbalance_lines(portfolio.name, report)))

    def rebalance(self):
        """PIERCY-09: Suggest the trades that restore the target weights."""
        portfolio = self.choose()
        text = input("Targets in percent, such as stock=60, bond=30, "
                     "cash=10: ")
        code, targets = parse_targets_text(text)
        if code != OK:
            print(describe(code))
            return
        tolerance = menu.read_number(
            "Allowed gap in percentage points (0 trades every type that "
            "is off target): ")
        min_trade = menu.read_number(
            f"Smallest trade to suggest in {portfolio.base_currency} "
            "(0 for no limit): ")
        code, report = suggest_rebalancing(
            portfolio, targets, tolerance, min_trade)
        if code != OK:
            print(describe(code))
            return
        print("\n".join(rebalancing_lines(portfolio.name, report)))

    def view(self):
        """Show every portfolio and its holdings."""
        if not self.portfolios:
            print("You have no portfolios yet.")
            return
        for portfolio in self.portfolios.values():
            print(f"\n{portfolio.name} "
                  f"({portfolio.account_type}, {portfolio.base_currency})")
            if not portfolio.holdings:
                print("  No holdings yet.")
            for holding in portfolio.holdings.values():
                print(holding_line(holding))
                if holding.symbol in portfolio.prices:
                    print(f"    latest price "
                          f"{portfolio.prices[holding.symbol]:,.2f}")

    def save(self):
        """PIERCY-03: Save every portfolio to a file."""
        if not self.portfolios:
            print("You have no portfolios to save.")
            return
        path = input(
            f"File to save to (Enter for {DEFAULT_FILE}): ").strip()
        path = path or DEFAULT_FILE
        code = save_portfolios(self.portfolios, path)
        if code != OK:
            print(describe(code))
            return
        print(f"Saved {len(self.portfolios)} portfolio(s) to {path}.")

    def load(self):
        """PIERCY-03: Load portfolios from a file."""
        path = input(
            f"File to load (Enter for {DEFAULT_FILE}): ").strip()
        path = path or DEFAULT_FILE
        if self.portfolios:
            answer = input(
                "Loading replaces your current portfolios. Continue? (y/n): ")
            if answer.strip().lower() != "y":
                print("Nothing was loaded.")
                return
        code, loaded = load_portfolios(path)
        if code != OK:
            print(describe(code))
            return
        self.portfolios = loaded
        print(f"Loaded {len(loaded)} portfolio(s) from {path}.")


PORTFOLIO_MENU = PortfolioMenu()


def open_menu():
    """Show the portfolio menu."""
    PORTFOLIO_MENU.open()
