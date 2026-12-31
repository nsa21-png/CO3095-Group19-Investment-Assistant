# RHEMA-03: concolic testing of check_amount and check_whole

The paths and conditions are in `validation_tree.md` in the symbolic_execution folder. Each seed passes every check, so each new run negates one of them, from last to first.

## check_amount

| Run | Starts from | Constraint negated | New input | Path | Expected result |
|---|---|---|---|---|---|
| 1 | – | none, this is the seed | `check_amount("Cost", 5)` | A4 | no error |
| 2 | run 1 | C3 becomes true | `check_amount("Cost", -1)` | A3 | ValueError |
| 3 | run 1 | C2 becomes true | `check_amount("Cost", float("inf"))` | A2 | ValueError |
| 4 | run 1 | C1 becomes true | `check_amount("Cost", "5")` | A1 | ValueError |

## check_whole

| Run | Starts from | Constraint negated | New input | Path | Expected result |
|---|---|---|---|---|---|
| 1 | – | none, this is the seed | `check_whole("Years", 5, 1, 10)` | W4 | no error |
| 2 | run 1 | C3 becomes true | `check_whole("Years", 11, 1, 10)` | W3 | ValueError |
| 3 | run 1 | C2 becomes true | `check_whole("Years", 0, 1, 10)` | W2 | ValueError |
| 4 | run 1 | C1 becomes true | `check_whole("Years", 5.5, 1, 10)` | W1 | ValueError |

## One negation in full

Run 1 of check_whole followed W4, whose path condition is:

¬C1 ∧ ¬C2 ∧ ¬C3

Keep the constraints before C3 and negate C3, which is `value > high`:

¬C1 ∧ ¬C2 ∧ C3

The value must be a whole number above 10. The input 11 satisfies this. It follows W3, and the function should raise ValueError.
