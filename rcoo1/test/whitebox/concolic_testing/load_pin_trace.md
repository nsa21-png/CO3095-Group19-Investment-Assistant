# RHEMA-05: concolic testing of load_pin

The path numbers and the decisions C1 to C4 are in `load_pin_tree.md` in the symbolic_execution folder. The seed is a file holding the record made by `create_pin("2580", "2580")`.

## Runs

The seed passes every check, so each new run negates one of them, from last to first.

| Run | Starts from | Constraint negated | New file | Path | Expected result |
|---|---|---|---|---|---|
| 1 | – | none, this is the seed | the seed record | P5 | the same record |
| 2 | run 1 | C4 becomes true | `{"salt": "ab"}` | P4 | ValueError |
| 3 | run 1 | C3 becomes true | `[]` | P3 | ValueError |
| 4 | run 1 | C2 becomes true | `not json` | P2 | ValueError |
| 5 | run 1 | C1 becomes true | no file | P1 | None |

## One negation in full

Run 1 followed P5, whose path condition is:

¬C1 ∧ ¬C2 ∧ ¬C3 ∧ ¬C4

Keep the constraints before C3 and negate C3, which is `not isinstance(record, dict)`:

¬C1 ∧ ¬C2 ∧ C3

So the file must exist and hold JSON that is not a dictionary. A file holding `[]` satisfies this. It follows P3, and the function should raise ValueError.
