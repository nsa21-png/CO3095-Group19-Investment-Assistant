# RHEMA-05: concolic testing of unlock

The path numbers and the decisions are in `unlock_tree.md` in the symbolic_execution folder. The seed is a saved PIN with no wrong attempts, and the right PIN, 2580, typed first time.

## Runs

| Run | Starts from | Constraint changed | Saved file | Typed PINs | Path | Expected result |
|---|---|---|---|---|---|---|
| 1 | – | none, this is the seed | failed = 0 | `2580` | P3 | True |
| 2 | run 1 | I1 becomes locked | failed = 2 | `1` | P4 | False |
| 3 | run 1 | I1 becomes wrong | failed = 0 | `1`, `2580` | P5 | True |
| 4 | run 3 | I2 becomes locked | failed = 1 | `1`, `2` | P6 | False |
| 5 | run 3 | I2 becomes wrong | failed = 0 | `1`, `2`, `2580` | P7 | True |
| 6 | run 5 | I3 becomes locked | failed = 0 | `1`, `2`, `3` | P8 | False |
| 7 | run 1 | C2 becomes true | no file | none | P2 | True |
| 8 | run 1 | C1 becomes true | damaged | none | P1 | False |

## One change in full

Run 3 followed P5, whose path condition is:

valid ∧ I1 wrong ∧ I2 ok

Keep the constraints before I2 and change I2, so that the second PIN is wrong too:

valid ∧ I1 wrong ∧ I2 wrong

The loop then runs a third time. Typing `1`, `2` and then `2580` satisfies this and follows P7, and the function should return True after asking three times.
