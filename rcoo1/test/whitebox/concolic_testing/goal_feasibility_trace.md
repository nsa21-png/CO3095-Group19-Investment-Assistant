# RHEMA-08: concolic testing of goal_feasibility

1. Run the seed input and note each decision the program makes.
2. Take one constraint from an earlier run, keep those before it and negate it.
3. Solve the new path condition by hand to get a new input.
4. Run that input, note its decisions, check the result and repeat until the listed paths are covered.

The path numbers and the conditions C1 to C11 and D1 to D5 are in `goal_feasibility_tree.md` in the symbolic_execution folder.

## Seed input

In the inputs, `goal(12000, 0, 5)` is a goal with a target of £12,000, nothing saved and 5 years left.

| Input | Value |
|---|---|
| goal | `goal(12000, 0, 5)` |
| monthly | `200` |
| affordable | `300` |
| rate | `0` |

## Runs

Valid paths are explored first, then the input checks from last to first.

| Run | Starts from | Constraint negated | New input | Path | Expected result |
|---|---|---|---|---|---|
| 1 | – | none, this is the seed | `seed input` | P14 | on track; worth £12,000.00; needs £200.00 a month; 5 years |
| 2 | run 1 | D4 becomes true | `goal = goal(12000, 10000, 1), rate = 10` | P12 | on track; worth £13,508.11; needs £79.75 a month; 1 year; warning |
| 3 | run 2 | D5 becomes false | `goal = goal(4800, 0, 2)` | P13 | on track; worth £4,800.00; needs £200.00 a month; 2 years |
| 4 | run 1 | D1 becomes false | `goal = goal(13000, 10000, 1), monthly = 100, rate = 10` | P15 | save more; worth £12,254.05; needs £159.49 a month; 1 year; warning |
| 5 | run 4 | D5 becomes false | `goal = goal(4800, 0, 2), monthly = 100` | P16 | save more; worth £2,400.00; needs £200.00 a month; 2 years |
| 6 | run 4 | D4 becomes false | `monthly = 100` | P17 | save more; worth £6,000.00; needs £200.00 a month; 5 years |
| 7 | run 4 | D2 becomes false | `goal = goal(20000, 10000, 1), rate = 10` | P18 | extend deadline; worth £13,508.11; needs £717.68 a month; 2 years; warning |
| 8 | run 7 | D5 becomes false | `goal = goal(12000, 0, 2)` | P19 | extend deadline; worth £4,800.00; needs £500.00 a month; 4 years |
| 9 | run 7 | D4 becomes false | `goal = goal(30000, 0, 5)` | P20 | extend deadline; worth £12,000.00; needs £500.00 a month; 9 years |
| 10 | run 7 | D3 becomes false | `goal = goal(9000000, 10000, 1), rate = 10` | P21 | unrealistic; worth £13,508.11; needs £716,795.49 a month; over 50 years; warning |
| 11 | run 10 | D5 becomes false | `goal = goal(1000000, 0, 2)` | P22 | unrealistic; worth £4,800.00; needs £41,666.67 a month; over 50 years |
| 12 | run 10 | D4 becomes false | `goal = goal(1000000, 0, 5)` | P23 | unrealistic; worth £12,000.00; needs £16,666.67 a month; over 50 years |
| 13 | run 1 | C11 becomes true | `monthly = 301` | P11 | ValueError |
| 14 | run 1 | C10 becomes true | `rate = 20.5` | P10 | ValueError |
| 15 | run 1 | C9 becomes true | `rate = -1` | P9 | ValueError |
| 16 | run 1 | C8 becomes true | `rate = float("inf")` | P8 | ValueError |
| 17 | run 1 | C7 becomes true | `rate = "100"` | P7 | ValueError |
| 18 | run 1 | C6 becomes true | `affordable = -1` | P6 | ValueError |
| 19 | run 1 | C5 becomes true | `affordable = float("inf")` | P5 | ValueError |
| 20 | run 1 | C4 becomes true | `affordable = "100"` | P4 | ValueError |
| 21 | run 1 | C3 becomes true | `monthly = -1` | P3 | ValueError |
| 22 | run 1 | C2 becomes true | `monthly = float("inf")` | P2 | ValueError |
| 23 | run 1 | C1 becomes true | `monthly = "100"` | P1 | ValueError |

## One negation in full

Run 1 followed P14, whose path condition is:

valid ∧ D1 ∧ ¬D4

Keep the constraints before D4 and negate D4, which is `years < 5`:

valid ∧ D1 ∧ D4

The input `goal = goal(12000, 10000, 1), rate = 10` satisfies this. Running it follows P12, so its full path condition is:

valid ∧ D1 ∧ D4 ∧ D5

The function should return on track; worth £13,508.11; needs £79.75 a month; 1 year; warning.
