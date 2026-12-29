# RHEMA-04: concolic testing of final_risk_profile

1. Run the seed input and note each decision the program makes.
2. Take one constraint from an earlier run, keep those before it and negate it.
3. Solve the new path condition by hand to get a new input.
4. Run that input, note its decisions, check the result and repeat until the listed paths are covered.

The path numbers and the conditions C1 to C4 and D1 to D5 are in `final_risk_profile_tree.md` in the symbolic_execution folder.

## Seed input

| Input | Value |
|---|---|
| tolerance | `"high"` |
| capacity | `"high"` |
| experience | `"advanced"` |
| consistent | `True` |

## Runs

Valid paths are explored first, then the input checks from last to first.

| Run | Starts from | Constraint negated | New input | Path | Expected result |
|---|---|---|---|---|---|
| 1 | – | none, this is the seed | `seed input` | P9 | level: high, limited_by: both |
| 2 | run 1 | D5 becomes true | `consistent = False` | P8 | level: medium, limited_by: answers |
| 3 | run 1 | D4 becomes true | `experience = "beginner"` | P7 | level: medium, limited_by: experience |
| 4 | run 1 | D3 becomes false | `tolerance = "medium", capacity = "medium"` | P10 | level: medium, limited_by: both |
| 5 | run 1 | D2 becomes true | `capacity = "medium"` | P6 | level: medium, limited_by: capacity |
| 6 | run 1 | D1 becomes true | `tolerance = "low"` | P5 | level: low, limited_by: tolerance |
| 7 | run 1 | C4 becomes true | `consistent = "yes"` | P4 | ValueError |
| 8 | run 1 | C3 becomes true | `experience = "expert"` | P3 | ValueError |
| 9 | run 1 | C2 becomes true | `capacity = "none"` | P2 | ValueError |
| 10 | run 1 | C1 becomes true | `tolerance = "extreme"` | P1 | ValueError |

## One negation in full

Run 1 followed P9, whose path condition is:

valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ ¬D4 ∧ ¬D5

Keep the constraints before D5 and negate D5, which is `not consistent`:

valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ ¬D4 ∧ D5

The input `consistent = False` satisfies this. Running it follows P8, so its full path condition is:

valid ∧ ¬D1 ∧ ¬D2 ∧ D3 ∧ ¬D4 ∧ D5

The function should return level: medium, limited_by: answers.
