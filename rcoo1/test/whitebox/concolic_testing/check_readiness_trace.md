# RHEMA-09: concolic testing of check_readiness

1. Run the seed input and note each decision the program makes.
2. Take one constraint from an earlier run, keep those before it and negate it.
3. Solve the new path condition by hand to get a new input.
4. Run that input, note its decisions, check the result and repeat until the listed paths are covered.

The path numbers and the conditions C1 to C11 and D1 to D5 are in `check_readiness_tree.md` in the symbolic_execution folder.

## Seed input

In the inputs, `investor(36000, 2000, 30000)` has an income of £36,000 a year, expenses of £2,000 a month and savings of £30,000. `goal(9000, 2)` has £9,000 saved and 2 years left.

| Input | Value |
|---|---|
| profile | `investor(36000, 2000, 30000)` |
| goals | `[]` |
| debt | `0` |
| amount | `10000` |
| years | `10` |

## Runs

Valid paths are explored first, then the input checks from last to first.

| Run | Starts from | Constraint negated | New input | Path | Expected result |
|---|---|---|---|---|---|
| 1 | – | none, this is the seed | `seed input` | P35 | ready; no messages; safe amount £18,000 |
| 2 | run 1 | D5 becomes true | `years = 2` | P34 | not ready; NEEDED_SOON; safe amount £18,000 |
| 3 | run 1 | D4 becomes true | `goals = [goal(9000, 2), goal(4000, 8)], years = 2` | P32 | not ready; NEEDED_SOON, THIN_SAVINGS; safe amount £9,000 |
| 4 | run 3 | D5 becomes false | `goals = [goal(9000, 2), goal(4000, 8)]` | P33 | nearly ready; THIN_SAVINGS; safe amount £9,000 |
| 5 | run 1 | D3 becomes true | `amount = 27000, years = 2` | P30 | not ready; LOW_SAVINGS, NEEDED_SOON; safe amount £18,000 |
| 6 | run 5 | D5 becomes false | `amount = 27000` | P31 | not ready; LOW_SAVINGS; safe amount £18,000 |
| 7 | run 1 | D2 becomes true | `debt = 500, amount = 27000, years = 2` | P24 | not ready; DEBT, LOW_SAVINGS, NEEDED_SOON; safe amount £18,000 |
| 8 | run 7 | D5 becomes false | `debt = 500, amount = 27000` | P25 | not ready; DEBT, LOW_SAVINGS; safe amount £18,000 |
| 9 | run 7 | D3 becomes false | `goals = [goal(9000, 2), goal(4000, 8)], debt = 500, years = 2` | P26 | not ready; DEBT, NEEDED_SOON, THIN_SAVINGS; safe amount £9,000 |
| 10 | run 9 | D5 becomes false | `goals = [goal(9000, 2), goal(4000, 8)], debt = 500` | P27 | not ready; DEBT, THIN_SAVINGS; safe amount £9,000 |
| 11 | run 9 | D4 becomes false | `debt = 500, years = 2` | P28 | not ready; DEBT, NEEDED_SOON; safe amount £18,000 |
| 12 | run 11 | D5 becomes false | `debt = 500` | P29 | not ready; DEBT; safe amount £18,000 |
| 13 | run 1 | D1 becomes true | `profile = investor(12000, 2000, 30000), debt = 500, amount = 27000, years = 2` | P12 | not ready; OVERSPENDING, DEBT, LOW_SAVINGS, NEEDED_SOON; safe amount £18,000 |
| 14 | run 13 | D5 becomes false | `profile = investor(12000, 2000, 30000), debt = 500, amount = 27000` | P13 | not ready; OVERSPENDING, DEBT, LOW_SAVINGS; safe amount £18,000 |
| 15 | run 13 | D3 becomes false | `profile = investor(12000, 2000, 30000), goals = [goal(9000, 2), goal(4000, 8)], debt = 500, years = 2` | P14 | not ready; OVERSPENDING, DEBT, NEEDED_SOON, THIN_SAVINGS; safe amount £9,000 |
| 16 | run 15 | D5 becomes false | `profile = investor(12000, 2000, 30000), goals = [goal(9000, 2), goal(4000, 8)], debt = 500` | P15 | not ready; OVERSPENDING, DEBT, THIN_SAVINGS; safe amount £9,000 |
| 17 | run 15 | D4 becomes false | `profile = investor(12000, 2000, 30000), debt = 500, years = 2` | P16 | not ready; OVERSPENDING, DEBT, NEEDED_SOON; safe amount £18,000 |
| 18 | run 17 | D5 becomes false | `profile = investor(12000, 2000, 30000), debt = 500` | P17 | not ready; OVERSPENDING, DEBT; safe amount £18,000 |
| 19 | run 13 | D2 becomes false | `profile = investor(12000, 2000, 30000), amount = 27000, years = 2` | P18 | not ready; OVERSPENDING, LOW_SAVINGS, NEEDED_SOON; safe amount £18,000 |
| 20 | run 19 | D5 becomes false | `profile = investor(12000, 2000, 30000), amount = 27000` | P19 | not ready; OVERSPENDING, LOW_SAVINGS; safe amount £18,000 |
| 21 | run 19 | D3 becomes false | `profile = investor(12000, 2000, 30000), goals = [goal(9000, 2), goal(4000, 8)], years = 2` | P20 | not ready; OVERSPENDING, NEEDED_SOON, THIN_SAVINGS; safe amount £9,000 |
| 22 | run 21 | D5 becomes false | `profile = investor(12000, 2000, 30000), goals = [goal(9000, 2), goal(4000, 8)]` | P21 | not ready; OVERSPENDING, THIN_SAVINGS; safe amount £9,000 |
| 23 | run 21 | D4 becomes false | `profile = investor(12000, 2000, 30000), years = 2` | P22 | not ready; OVERSPENDING, NEEDED_SOON; safe amount £18,000 |
| 24 | run 23 | D5 becomes false | `profile = investor(12000, 2000, 30000)` | P23 | not ready; OVERSPENDING; safe amount £18,000 |
| 25 | run 1 | C11 becomes true | `amount = 30001` | P11 | ValueError |
| 26 | run 1 | C10 becomes true | `amount = 0` | P10 | ValueError |
| 27 | run 1 | C9 becomes true | `years = 61` | P9 | ValueError |
| 28 | run 1 | C8 becomes true | `years = -1` | P8 | ValueError |
| 29 | run 1 | C7 becomes true | `years = 5.5` | P7 | ValueError |
| 30 | run 1 | C6 becomes true | `amount = -1` | P6 | ValueError |
| 31 | run 1 | C5 becomes true | `amount = float("inf")` | P5 | ValueError |
| 32 | run 1 | C4 becomes true | `amount = "100"` | P4 | ValueError |
| 33 | run 1 | C3 becomes true | `debt = -1` | P3 | ValueError |
| 34 | run 1 | C2 becomes true | `debt = float("inf")` | P2 | ValueError |
| 35 | run 1 | C1 becomes true | `debt = "100"` | P1 | ValueError |

## One negation in full

Run 1 followed P35, whose path condition is:

valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ ¬D4 ∧ ¬D5

Keep the constraints before D5 and negate D5, which is `years < 5`:

valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ ¬D4 ∧ D5

The input `years = 2` satisfies this. Running it follows P34, so its full path condition is:

valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ ¬D4 ∧ D5

The function should return not ready; NEEDED_SOON; safe amount £18,000.
