# RHEMA-03: concolic testing of assess_capacity

1. Run the seed input and note each decision the program makes.
2. Take one constraint, keep those before it and negate it.
3. Solve the new path condition by hand to get a new input.
4. Run that input, check the result and repeat until the listed paths are covered.

The path numbers match `assess_capacity_tree.md` in the symbolic_execution folder.

## Seed input

| Input | Value |
|---|---|
| annual_income | `36000` |
| monthly_expenses | `2000` |
| savings | `12000` |
| debt | `0` |
| years | `10` |

## Runs

Valid paths are explored first, then the input checks from last to first.

| Run | Constraint now made true | New input | Path | Expected result |
|---|---|---|---|---|
| 1 | none, this is the seed | `seed input` | P24 | level: high, points: 8, months_covered: 6.0 |
| 2 | `monthly_expenses == 0` | `monthly_expenses = 0` | P23 | level: high, points: 8, months_covered: float(inf) |
| 3 | `0 < annual_income / 12 - monthly_expenses < 0.2 * annual_income / 12 and debt == 0` | `monthly_expenses = 2500, savings = 15000` | P22 | level: high, points: 7, months_covered: 6.0 |
| 4 | `debt > savings and savings / monthly_expenses >= 6 and years >= 10` | `debt = 12001` | P21 | level: medium, points: 6, months_covered: 6.0 |
| 5 | `3 <= savings / monthly_expenses < 6 and 0 < debt <= savings and 5 <= years < 10` | `savings = 6000, debt = 6000, years = 5` | P20 | level: medium, points: 5, months_covered: 3.0 |
| 6 | `years < 10 and debt > savings and savings / monthly_expenses < 6 and annual_income / 12 == monthly_expenses` | `monthly_expenses = 3000, savings = 9000, debt = 9001, years = 5` | P19 | level: low, points: 2, months_covered: 3.0 |
| 7 | `years < 5 and savings / monthly_expenses >= 6 and debt == 0` | `years = 4` | P18 | level: low, points: 6, months_covered: 6.0 |
| 8 | `monthly_expenses > 0 and savings / monthly_expenses < 3 and annual_income / 12 >= monthly_expenses` | `savings = 5000` | P17 | level: low, points: 6, months_covered: 2.5 |
| 9 | `annual_income / 12 < monthly_expenses` | `monthly_expenses = 3001, savings = 20000` | P16 | level: low, points: 6, months_covered: 6.7 |
| 10 | `years > 60` | `years = 61` | P15 | ValueError |
| 11 | `years < 0` | `years = -1` | P14 | ValueError |
| 12 | `type(years) is not int` | `years = 5.5` | P13 | ValueError |
| 13 | `debt < 0` | `debt = -1` | P12 | ValueError |
| 14 | `not math.isfinite(debt)` | `debt = float("inf")` | P11 | ValueError |
| 15 | `type(debt) not in (int, float)` | `debt = "100"` | P10 | ValueError |
| 16 | `savings < 0` | `savings = -1` | P9 | ValueError |
| 17 | `not math.isfinite(savings)` | `savings = float("inf")` | P8 | ValueError |
| 18 | `type(savings) not in (int, float)` | `savings = "100"` | P7 | ValueError |
| 19 | `monthly_expenses < 0` | `monthly_expenses = -1` | P6 | ValueError |
| 20 | `not math.isfinite(monthly_expenses)` | `monthly_expenses = float("inf")` | P5 | ValueError |
| 21 | `type(monthly_expenses) not in (int, float)` | `monthly_expenses = "100"` | P4 | ValueError |
| 22 | `annual_income < 0` | `annual_income = -1` | P3 | ValueError |
| 23 | `not math.isfinite(annual_income)` | `annual_income = float("inf")` | P2 | ValueError |
| 24 | `type(annual_income) not in (int, float)` | `annual_income = "100"` | P1 | ValueError |

## One negation in full

Run 23 aims for P2. The seed run made `not math.isfinite(annual_income)` false. Negating that constraint while keeping the ones before it gives a new path condition. The input `annual_income = float("inf")` satisfies it, so the function should raise ValueError.
