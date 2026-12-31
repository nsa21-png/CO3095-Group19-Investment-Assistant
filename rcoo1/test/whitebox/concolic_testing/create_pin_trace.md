# RHEMA-05: concolic testing of create_pin

1. Run the seed input and note each decision the program makes.
2. Take one constraint from an earlier run, keep those before it and negate it.
3. Solve the new path condition by hand to get a new input.
4. Run that input, check the result and repeat until every path is covered.

The path numbers and the decisions C1 to C9 are in `create_pin_tree.md` in the symbolic_execution folder.

## Seed input

| Input | Value |
|---|---|
| pin | `"2580"` |
| confirmation | `"2580"` |

## Runs

The seed passes every check, so each new run negates one of them, from last to first.

| Run | Starts from | Constraint negated | New input | Path | Expected result |
|---|---|---|---|---|---|
| 1 | – | none, this is the seed | `seed input` | P10 | record with failed 0 and locked until 0 |
| 2 | run 1 | C9 becomes true | `pin = "2580", confirmation = "2581"` | P9 | ValueError |
| 3 | run 1 | C8 becomes true | `pin = "6543", confirmation = "6543"` | P8 | ValueError |
| 4 | run 1 | C7 becomes true | `pin = "3456", confirmation = "3456"` | P7 | ValueError |
| 5 | run 1 | C6 becomes true | `pin = "2888", confirmation = "2888"` | P6 | ValueError |
| 6 | run 1 | C5 becomes true | `pin = "258025802", confirmation = "258025802"` | P5 | ValueError |
| 7 | run 1 | C4 becomes true | `pin = "258", confirmation = "258"` | P4 | ValueError |
| 8 | run 1 | C3 becomes true | `pin = "25a0", confirmation = "25a0"` | P3 | ValueError |
| 9 | run 1 | C2 becomes true | `pin = "٢٥٨٠", confirmation = "٢٥٨٠"` | P2 | ValueError |
| 10 | run 1 | C1 becomes true | `pin = 2580, confirmation = 2580` | P1 | ValueError |

## One negation in full

Run 1 followed P10, whose path condition is:

¬C1 ∧ … ∧ ¬C9

Keep the constraints before C6 and negate C6, which is true when a digit appears three times in a row:

¬C1 ∧ … ∧ ¬C5 ∧ C6

So the PIN must be 4 to 8 digits with one of them three times in a row. The input `pin = "2888", confirmation = "2888"` satisfies this. It follows P6, and the function should raise ValueError.
