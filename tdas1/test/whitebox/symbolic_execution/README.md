# Symbolic execution trees

Each drawing follows a function in [products.py](../../../../investment_assistant/products.py).
Follow the true or false edges to an outcome. Each R number identifies the
same run in the linked table and JSON file. A loop can run once in a drawing
and twice in the full set of test inputs.

1. [Catalogue search](catalogue_search_tree.md) has 41 paths. Start with the
   price limits, then follow the relevant type filter.
2. [Watchlist](watchlist_tree.md) has 20 paths. P01 to P20 match the
   [report table](watchlist_report.md).
3. [Price alerts](price_alerts_tree.md) has 9 paths for an empty or single rule list.
4. [Recommended asset mix](recommended_asset_mix_tree.md) has 25 paths.
   Each of its two loops can run once.
5. [Product recommendations](product_recommendations_tree.md) has 16 paths
   through the budget and quote checks.
6. [Risk measures](risk_measures_tree.md) has 8 paths. Two observations
   give one period.
7. [Diversification score](diversification_score_tree.md) has 8 paths with
   at most one holding.

The [amount conversion tree](amounts_tree.md) shows the six paths through
the shared monetary input checks. These are counted once, separately from
the 127 paths above.
