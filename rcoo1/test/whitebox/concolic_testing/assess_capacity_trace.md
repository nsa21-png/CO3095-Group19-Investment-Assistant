# RHEMA-03: concolic testing of assess_capacity

1. Run the seed input and note each decision the program makes.
2. Take one constraint from an earlier run, keep those before it and negate it.
3. Solve the new path condition by hand to get a new input.
4. Run that input, note its decisions, check the result and repeat until the listed paths are covered.

The path numbers and the conditions C1 to C15 and D1 to D10 are in `assess_capacity_tree.md` in the symbolic_execution folder.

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

| Run | Starts from | Constraint negated | New input | Path | Expected result |
|---|---|---|---|---|---|
| 1 | – | none, this is the seed | `seed input` | P17 | level: high, points: 8, months_covered: 6.0 |
| 2 | run 1 | D8 becomes false | `years = 4` | P18 | level: low, points: 6, months_covered: 6.0 |
| 3 | run 1 | D6 becomes false | `debt = 12001` | P19 | level: medium, points: 6, months_covered: 6.0 |
| 4 | run 1 | D5 becomes false | `monthly_expenses = 2500, savings = 15000` | P20 | level: high, points: 7, months_covered: 6.0 |
| 5 | run 1 | D4 becomes false | `monthly_expenses = 3001, savings = 20000` | P21 | level: low, points: 6, months_covered: 6.7 |
| 6 | run 1 | D2 becomes false | `savings = 6000, debt = 6000, years = 5` | P22 | level: medium, points: 5, months_covered: 3.0 |
| 7 | run 6 | D4 becomes false | `monthly_expenses = 3000, savings = 9000, debt = 9001, years = 5` | P23 | level: low, points: 2, months_covered: 3.0 |
| 8 | run 6 | D3 becomes false | `savings = 5000` | P24 | level: low, points: 6, months_covered: 2.5 |
| 9 | run 1 | D1 becomes true | `monthly_expenses = 0` | P16 | level: high, points: 8, months_covered: infinite |
| 10 | run 1 | C15 becomes true | `years = 61` | P15 | ValueError |
| 11 | run 1 | C14 becomes true | `years = -1` | P14 | ValueError |
| 12 | run 1 | C13 becomes true | `years = 5.5` | P13 | ValueError |
| 13 | run 1 | C12 becomes true | `debt = -1` | P12 | ValueError |
| 14 | run 1 | C11 becomes true | `debt = float("inf")` | P11 | ValueError |
| 15 | run 1 | C10 becomes true | `debt = "100"` | P10 | ValueError |
| 16 | run 1 | C9 becomes true | `savings = -1` | P9 | ValueError |
| 17 | run 1 | C8 becomes true | `savings = float("inf")` | P8 | ValueError |
| 18 | run 1 | C7 becomes true | `savings = "100"` | P7 | ValueError |
| 19 | run 1 | C6 becomes true | `monthly_expenses = -1` | P6 | ValueError |
| 20 | run 1 | C5 becomes true | `monthly_expenses = float("inf")` | P5 | ValueError |
| 21 | run 1 | C4 becomes true | `monthly_expenses = "100"` | P4 | ValueError |
| 22 | run 1 | C3 becomes true | `annual_income = -1` | P3 | ValueError |
| 23 | run 1 | C2 becomes true | `annual_income = float("inf")` | P2 | ValueError |
| 24 | run 1 | C1 becomes true | `annual_income = "100"` | P1 | ValueError |

## One negation in full

Run 1 followed P17, whose path condition is:

valid ∧ ¬D1 ∧ D2 ∧ D4 ∧ D5 ∧ D6 ∧ D8

Keep the constraints before D8 and negate D8, which is `years >= 10`:

valid ∧ ¬D1 ∧ D2 ∧ D4 ∧ D5 ∧ D6 ∧ ¬D8

The input `years = 4` satisfies this. Running it follows P18, so its full path condition is:

valid ∧ ¬D1 ∧ D2 ∧ D4 ∧ D5 ∧ D6 ∧ ¬D8 ∧ ¬D9

The function should return level: low, points: 6, months_covered: 6.0.
