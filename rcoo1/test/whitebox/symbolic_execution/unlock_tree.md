# RHEMA-05: symbolic execution of unlock

The saved PIN file and the typed PINs start as symbols instead of values. Each decision adds a constraint to the path condition (PC). A file and PINs are then chosen by hand that satisfy the PC.

## Decisions

| Decision | Condition |
|---|---|
| C1 | `load_pin` raises ValueError, because the file is damaged |
| C2 | `record is None`, because no PIN has been set |
| I1, I2, I3 | the status from `log_in` in the first, second and third loop iteration: ok, wrong or locked |

"valid" means ¬C1 ∧ ¬C2.

The code tests the status with two decisions, `== "ok"` and then `== "locked"`. If both are false, the status is wrong and the loop runs again. Three wrong PINs always lock the login, so the third status cannot be wrong and the loop cannot run a fourth time. This gives 8 possible paths, and all eight are tested.

## Symbolic tree

```mermaid
flowchart TD
    S(["unlock"]) --> C1{{"C1: file is damaged"}}
    C1 -- true --> P1["P1: False"]
    C1 -- false --> C2{{"C2: record is None"}}
    C2 -- true --> P2["P2: True"]
    C2 -- false --> A1{{"I1: status == 'ok'"}}
    A1 -- true --> P3["P3: True"]
    A1 -- false --> B1{{"I1: status == 'locked'"}}
    B1 -- true --> P4["P4: False"]
    B1 -- false --> A2{{"I2: status == 'ok'"}}
    A2 -- true --> P5["P5: True"]
    A2 -- false --> B2{{"I2: status == 'locked'"}}
    B2 -- true --> P6["P6: False"]
    B2 -- false --> A3{{"I3: status == 'ok'"}}
    A3 -- true --> P7["P7: True"]
    A3 -- false --> P8["P8: False, locked"]
```

## Path conditions and test inputs

The right PIN is 2580. "failed" is the number of wrong PINs already saved in the file.

| Path | Path condition | Saved file | Typed PINs | Expected result |
|---|---|---|---|---|
| P1 | C1 | damaged | none | False |
| P2 | ¬C1 ∧ C2 | no file | none | True |
| P3 | valid ∧ I1 ok | failed = 0 | `2580` | True |
| P4 | valid ∧ I1 locked | failed = 2 | `1` | False |
| P5 | valid ∧ I1 wrong ∧ I2 ok | failed = 0 | `1`, `2580` | True |
| P6 | valid ∧ I1 wrong ∧ I2 locked | failed = 1 | `1`, `2` | False |
| P7 | valid ∧ I1 wrong ∧ I2 wrong ∧ I3 ok | failed = 0 | `1`, `2`, `2580` | True |
| P8 | valid ∧ I1 wrong ∧ I2 wrong ∧ I3 locked | failed = 0 | `1`, `2`, `3` | False |

The tests are in `test_unlock.py`, one for each path.
