# RHEMA-07: concolic testing of add_goal

1. Run the seed input and note each decision the program makes.
2. Take one constraint from an earlier run, keep those before it and negate it.
3. Solve the new path condition by hand to get a new input.
4. Run that input, note its decisions, check the result and repeat until the listed paths are covered.

The path numbers and the conditions C1 to C17 and D1 to D4 are in `add_goal_tree.md` in the symbolic_execution folder.

## Seed input

In the inputs, `goal("Car", 2, "low")` is an existing goal called Car, with 2 years left and a low priority. The new goal is called House.

| Input | Value |
|---|---|
| goals | `[goal("Car", 2, "low")]` |
| name | `"House"` |
| target | `20000` |
| saved | `5000` |
| years | `5` |
| priority | `"medium"` |

## Runs

Valid paths are explored first, then the input checks from last to first.

| Run | Starts from | Constraint negated | New input | Path | Expected result |
|---|---|---|---|---|---|
| 1 | – | none, this is the seed | `seed input` | P19 | order: House, Car; remaining 15000 |
| 2 | run 1 | D2 becomes false | `goals = [goal("Trip", 8, "medium")]` | P20 | order: House, Trip; remaining 15000 |
| 3 | run 2 | D4 becomes false | `goals = [goal("Trip", 1, "medium")]` | P21 | order: Trip, House; remaining 15000 |
| 4 | run 2 | D3 becomes false | `goals = [goal("Rent", 9, "high")]` | P22 | order: Rent, House; remaining 15000 |
| 5 | run 1 | D1 becomes true | `goals = []` | P18 | order: House; remaining 15000 |
| 6 | run 1 | C17 becomes true | `priority = "urgent"` | P17 | ValueError |
| 7 | run 1 | C16 becomes true | `years = 51` | P16 | ValueError |
| 8 | run 1 | C15 becomes true | `years = 0` | P15 | ValueError |
| 9 | run 1 | C14 becomes true | `years = 5.5` | P14 | ValueError |
| 10 | run 1 | C13 becomes true | `saved = 20000` | P13 | ValueError |
| 11 | run 1 | C12 becomes true | `target = 0` | P12 | ValueError |
| 12 | run 1 | C11 becomes true | `saved = -1` | P11 | ValueError |
| 13 | run 1 | C10 becomes true | `saved = float("inf")` | P10 | ValueError |
| 14 | run 1 | C9 becomes true | `saved = "100"` | P9 | ValueError |
| 15 | run 1 | C8 becomes true | `target = -1` | P8 | ValueError |
| 16 | run 1 | C7 becomes true | `target = float("inf")` | P7 | ValueError |
| 17 | run 1 | C6 becomes true | `target = "100"` | P6 | ValueError |
| 18 | run 1 | C5 becomes true | `name = " CAR "` | P5 | ValueError |
| 19 | run 1 | C4 becomes true | `name = "A" * 41` | P4 | ValueError |
| 20 | run 1 | C3 becomes true | `name = "   "` | P3 | ValueError |
| 21 | run 1 | C2 becomes true | `name = 5` | P2 | ValueError |
| 22 | run 1 | C1 becomes true | `goals = [goal(str(n), 1, "low") for n in range(10)]` | P1 | ValueError |

## One negation in full

Run 1 followed P19, whose path condition is:

valid ∧ ¬D1 ∧ D2

Keep the constraints before D2 and negate D2, which is `new goal has a higher priority`:

valid ∧ ¬D1 ∧ ¬D2

The input `goals = [goal("Trip", 8, "medium")]` satisfies this. Running it follows P20, so its full path condition is:

valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ D4

The function should return order: House, Trip; remaining 15000.
