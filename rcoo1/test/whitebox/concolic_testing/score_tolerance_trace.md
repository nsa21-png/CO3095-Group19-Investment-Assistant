# RHEMA-02: concolic testing of score_tolerance

1. Run the seed input and note each decision the program makes.
2. Take one constraint from an earlier run, keep those before it and negate it.
3. Solve the new path condition by hand to get a new input.
4. Run that input, note its decisions, check the result and repeat until the listed paths are covered.

The path numbers and the conditions C1 to C5 and D1 to D4 are in `score_tolerance_tree.md` in the symbolic_execution folder.

## Seed input

| Input | Value |
|---|---|
| answers | `[2, 2, 2, 2, 2]` |

## Runs

Valid paths are explored first, then the input checks from last to first.

| Run | Starts from | Constraint negated | New input | Path | Expected result |
|---|---|---|---|---|---|
| 1 | – | none, this is the seed | `seed input` | P11 | score: 10, level: medium, consistent: True |
| 2 | run 1 | D4 becomes true | `answers = [4, 1, 2, 2, 2]` | P10 | score: 11, level: medium, consistent: False |
| 3 | run 1 | D3 becomes true | `answers = [1, 4, 2, 2, 2]` | P9 | score: 11, level: medium, consistent: False |
| 4 | run 1 | D2 becomes false | `answers = [1, 4, 4, 4, 4]` | P12 | score: 17, level: high, consistent: False |
| 5 | run 4 | D3 becomes false | `answers = [4, 1, 4, 4, 3]` | P13 | score: 16, level: high, consistent: False |
| 6 | run 5 | D4 becomes false | `answers = [4, 4, 4, 3, 3]` | P14 | score: 18, level: high, consistent: True |
| 7 | run 1 | D1 becomes true | `answers = [1, 4, 1, 1, 1]` | P6 | score: 8, level: low, consistent: False |
| 8 | run 7 | D3 becomes false | `answers = [4, 1, 1, 1, 1]` | P7 | score: 8, level: low, consistent: False |
| 9 | run 8 | D4 becomes false | `answers = [1, 2, 2, 2, 2]` | P8 | score: 9, level: low, consistent: True |
| 10 | run 1 | C5 becomes true | `answers = [2, 2, 2, 2, 5]` | P5 | ValueError |
| 11 | run 1 | C4 becomes true | `answers = [0, 2, 2, 2, 2]` | P4 | ValueError |
| 12 | run 1 | C3 becomes true | `answers = [2, 2.5, 2, 2, 2]` | P3 | ValueError |
| 13 | run 1 | C2 becomes true | `answers = [2, 2, 2, 2]` | P2 | ValueError |
| 14 | run 1 | C1 becomes true | `answers = "22222"` | P1 | ValueError |

## One negation in full

Run 1 followed P11, whose path condition is:

valid ∧ ¬D1 ∧ D2 ∧ ¬D3 ∧ ¬D4

Keep the constraints before D4 and negate D4, which is `answers[0] == 4 and answers[1] == 1`:

valid ∧ ¬D1 ∧ D2 ∧ ¬D3 ∧ D4

The input `answers = [4, 1, 2, 2, 2]` satisfies this. Running it follows P10, so its full path condition is:

valid ∧ ¬D1 ∧ D2 ∧ ¬D3 ∧ D4

The function should return score: 11, level: medium, consistent: False.
