"""Holdings shared by the portfolio report tests."""

from investment_assistant.portfolio import Holding, Portfolio


def make_portfolio(count=1, priced=True):
    portfolio = Portfolio("Test Portfolio", "GIA", "GBP")
    for index in range(count):
        symbol = f"STOCK{index}"
        portfolio.holdings[symbol] = Holding(symbol, "stock", 2, 100)
        if priced:
            portfolio.prices[symbol] = 125
    return portfolio


def small_position(quantity=0.0001):
    """At a unit cost of one, a tiny holding can round to zero."""
    portfolio = make_portfolio(0)
    portfolio.holdings["SMALL"] = Holding("SMALL", "stock", quantity, 1)
    return portfolio
