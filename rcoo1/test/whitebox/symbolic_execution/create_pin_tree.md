# RHEMA-05: symbolic execution of create_pin

Both parameters start as symbols with their own names instead of values. Each decision adds a constraint to the path condition (PC). An input is then chosen by hand that satisfies the PC.

## Decisions

| Decision | Condition |
|---|---|
| C1 | `not isinstance(pin, str)` |
| C2 | `not pin.isascii()` |
| C3 | `not pin.isdigit()` |
| C4 | `len(pin) < 4` |
| C5 | `len(pin) > 8` |
| C6 | `len(set(pin)) == 1` |
| C7 | `pin in "0123456789"` |
| C8 | `pin in "9876543210"` |
| C9 | `pin != confirmation` |

The function is one chain of checks. A check that is true raises an error and ends the path, so a PIN is allowed only when all nine are false. This gives 10 possible paths, and all ten are tested.

The salt is random, so the tests check the parts of the result that do not depend on it.

## Symbolic tree

```mermaid
flowchart TD
    S(["create_pin"]) --> C1
    C1{{"C1: not isinstance(pin, str)"}}
    C1 -- true --> P1["P1: ValueError"]
    C1 -- false --> C2
    C2{{"C2: not pin.isascii()"}}
    C2 -- true --> P2["P2: ValueError"]
    C2 -- false --> C3
    C3{{"C3: not pin.isdigit()"}}
    C3 -- true --> P3["P3: ValueError"]
    C3 -- false --> C4
    C4{{"C4: len(pin) < 4"}}
    C4 -- true --> P4["P4: ValueError"]
    C4 -- false --> C5
    C5{{"C5: len(pin) > 8"}}
    C5 -- true --> P5["P5: ValueError"]
    C5 -- false --> C6
    C6{{"C6: len(set(pin)) == 1"}}
    C6 -- true --> P6["P6: ValueError"]
    C6 -- false --> C7
    C7{{"C7: pin in '0123456789'"}}
    C7 -- true --> P7["P7: ValueError"]
    C7 -- false --> C8
    C8{{"C8: pin in '9876543210'"}}
    C8 -- true --> P8["P8: ValueError"]
    C8 -- false --> C9
    C9{{"C9: pin != confirmation"}}
    C9 -- true --> P9["P9: ValueError"]
    C9 -- false --> P10
    P10["P10: PIN allowed"]
```

## Path conditions and test inputs

¬ means the decision is false. Inputs not mentioned keep the seed values:

| Input | Value |
|---|---|
| pin | `"2580"` |
| confirmation | `"2580"` |

| Path | Path condition | Input that satisfies it | Expected result |
|---|---|---|---|
| P1 | C1 | `pin = 2580, confirmation = 2580` | ValueError |
| P2 | ¬C1 ∧ C2 | `pin = "٢٥٨٠", confirmation = "٢٥٨٠"` | ValueError |
| P3 | ¬C1 ∧ ¬C2 ∧ C3 | `pin = "25a0", confirmation = "25a0"` | ValueError |
| P4 | ¬C1 ∧ … ∧ ¬C3 ∧ C4 | `pin = "258", confirmation = "258"` | ValueError |
| P5 | ¬C1 ∧ … ∧ ¬C4 ∧ C5 | `pin = "258025802", confirmation = "258025802"` | ValueError |
| P6 | ¬C1 ∧ … ∧ ¬C5 ∧ C6 | `pin = "7777", confirmation = "7777"` | ValueError |
| P7 | ¬C1 ∧ … ∧ ¬C6 ∧ C7 | `pin = "3456", confirmation = "3456"` | ValueError |
| P8 | ¬C1 ∧ … ∧ ¬C7 ∧ C8 | `pin = "6543", confirmation = "6543"` | ValueError |
| P9 | ¬C1 ∧ … ∧ ¬C8 ∧ C9 | `pin = "2580", confirmation = "2581"` | ValueError |
| P10 | ¬C1 ∧ … ∧ ¬C9 | `seed input` | record with failed 0 and locked until 0 |

The tests are in `test_create_pin.py`, one for each path.
