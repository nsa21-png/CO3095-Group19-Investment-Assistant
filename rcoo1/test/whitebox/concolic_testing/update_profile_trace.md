# RHEMA-06: concolic testing of update_profile

1. Run the seed input and note each decision the program makes.
2. Take one constraint from an earlier run, keep those before it and negate it.
3. Solve the new path condition by hand to get a new input.
4. Run that input, note its decisions, check the result and repeat until the listed paths are covered.

The path numbers, C1 to C5 and D1 to D3 are in `update_profile_tree.md` in the symbolic_execution folder.

## Seed input

| Input | Value |
|---|---|
| profile | `create_profile("Alex", 30, 30000, 1500, 5000, "beginner")` |
| changes | `{"savings": 6000}` |

## Runs

| Run | Starts from | Constraint negated | New input | Path | Expected result |
|---|---|---|---|---|---|
| 1 | – | none, this is the seed | `seed input` | P7 | changed: savings. check_capacity True, check_risk False |
| 2 | run 1 | D2 becomes true | `changes = {"savings": 6000, "experience": "advanced"}` | P6 | changed: savings, experience. check_capacity True, check_risk True |
| 3 | run 1 | D1 becomes false | `changes = {"name": "Sam"}` | P9 | changed: name. check_capacity False, check_risk False |
| 4 | run 3 | D2 becomes true | `changes = {"experience": "advanced"}` | P8 | changed: experience. check_capacity False, check_risk True |
| 5 | run 3 | D3 becomes false | `changes = {"savings": 5000}` | P10 | ValueError |
| 6 | run 1 | C5 becomes true | `changes = {"age": 17}` | P5 | ValueError |
| 7 | run 1 | C4 becomes true | `changes = {"email": "a@b.c"}` | P4 | ValueError |
| 8 | run 1 | C3 becomes true | `changes = {}` | P3 | ValueError |
| 9 | run 1 | C2 becomes true | `changes = ["savings"]` | P2 | ValueError |
| 10 | run 1 | C1 becomes true | `profile = None` | P1 | ValueError |

## One negation in full

Run 1 followed P7, whose path condition is:

valid ∧ D1 ∧ ¬D2

Keep the constraints before D2 and negate D2, so that experience changes as well:

valid ∧ D1 ∧ D2

The input `changes = {"savings": 6000, "experience": "advanced"}` satisfies this. It follows P6, so both checks should be True.
