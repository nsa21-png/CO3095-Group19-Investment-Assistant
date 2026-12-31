# RHEMA-05: concolic testing of log_in

1. Run the seed input and note each decision the program makes.
2. Take one constraint from an earlier run, keep those before it and negate it.
3. Solve the new path condition by hand to get a new input.
4. Run that input, note its decisions, check the result and repeat until the listed paths are covered.

The path numbers and the conditions C1 to C1 and D1 to D4 are in `log_in_tree.md` in the symbolic_execution folder.

## Seed input

| Input | Value |
|---|---|
| record | `RECORD` |
| pin | `"2580"` |
| now | `1000` |

## Runs

Valid paths are explored first, then the input checks from last to first.

| Run | Starts from | Constraint negated | New input | Path | Expected result |
|---|---|---|---|---|---|
| 1 | – | none, this is the seed | `seed input` | P5 | status ok, attempts left 3, failed 0, locked until 0 |
| 2 | run 1 | D3 becomes false | `pin = "0852", record = {**RECORD, "failed": 2, "locked_until": 0}` | P6 | status locked, attempts left 0, failed 3, locked until 1300 |
| 3 | run 2 | D4 becomes false | `pin = "0852"` | P7 | status wrong, attempts left 2, failed 1, locked until 0 |
| 4 | run 1 | D2 becomes true | `record = {**RECORD, "failed": 3, "locked_until": 900}` | P3 | status ok, attempts left 3, failed 0, locked until 0 |
| 5 | run 4 | D3 becomes false | `pin = "0852", record = {**RECORD, "failed": 3, "locked_until": 900}` | P4 | status wrong, attempts left 2, failed 1, locked until 0 |
| 6 | run 1 | D1 becomes true | `record = {**RECORD, "failed": 3, "locked_until": 1001}` | P2 | status locked, attempts left 0, failed 3, locked until 1001 |
| 7 | run 1 | C1 becomes true | `pin = 2580` | P1 | ValueError |

## One negation in full

Run 1 followed P5, whose path condition is:

valid ∧ ¬D1 ∧ ¬D2 ∧ D3

Keep the constraints before D3 and negate D3, which is `the PIN matches`:

valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3

The input `pin = "0852", record = {**RECORD, "failed": 2, "locked_until": 0}` satisfies this. Running it follows P6, so its full path condition is:

valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ D4

The function should return status locked, attempts left 0, failed 3, locked until 1300.
