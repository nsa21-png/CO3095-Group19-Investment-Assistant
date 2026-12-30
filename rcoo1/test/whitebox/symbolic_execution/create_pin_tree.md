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
| C6 | a digit appears 3 times in a row (decided by a loop, see below) |
| C7 | `pin in "0123456789"` |
| C8 | `pin in "9876543210"` |
| C9 | `pin != confirmation` |

The function is one chain of checks, and C6 contains a loop. A check that is true raises an error and ends the path, so a PIN is allowed only when all nine are false. This gives 10 possible paths, and all ten are tested.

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
    C6{{"C6: a digit appears 3 times in a row"}}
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
| P6 | ¬C1 ∧ … ∧ ¬C5 ∧ C6 | `pin = "2888", confirmation = "2888"` | ValueError |
| P7 | ¬C1 ∧ … ∧ ¬C6 ∧ C7 | `pin = "3456", confirmation = "3456"` | ValueError |
| P8 | ¬C1 ∧ … ∧ ¬C7 ∧ C8 | `pin = "6543", confirmation = "6543"` | ValueError |
| P9 | ¬C1 ∧ … ∧ ¬C8 ∧ C9 | `pin = "2580", confirmation = "2581"` | ValueError |
| P10 | ¬C1 ∧ … ∧ ¬C9 | `seed input` | record with failed 0 and locked until 0 |

## The loop in C6

C6 is decided by a loop that compares each digit with the one before it. Here it is followed step by step for a 4-digit PIN, whose digits are the symbols d1, d2, d3 and d4. The loop runs up to three times, with one new decision each time:

```mermaid
flowchart TD
    A{{"d1 = d2?"}} -- true --> B{{"d2 = d3?"}}
    A -- false --> E{{"d2 = d3?"}}
    B -- true --> L1["L1: ValueError"]
    B -- false --> D{{"d3 = d4?"}}
    D -- true --> L2["L2: go on to C7"]
    D -- false --> L3["L3: go on to C7"]
    E -- true --> F{{"d3 = d4?"}}
    E -- false --> G{{"d3 = d4?"}}
    F -- true --> L4["L4: ValueError"]
    F -- false --> L5["L5: go on to C7"]
    G -- true --> L6["L6: go on to C7"]
    G -- false --> L7["L7: go on to C7"]
```

That gives 7 possible paths through the loop, and all seven are tested. L1 and L4 follow P6. The others leave the loop and go on to C7. A longer PIN adds one more decision for each digit, and the loop tests cover those.

| Path | Path condition | Input | Result |
|---|---|---|---|
| L1 | d1 = d2 ∧ d2 = d3 | `"5552"` | ValueError |
| L2 | d1 = d2 ∧ d2 ≠ d3 ∧ d3 = d4 | `"5522"` | goes on to C7 |
| L3 | d1 = d2 ∧ d2 ≠ d3 ∧ d3 ≠ d4 | `"5528"` | goes on to C7 |
| L4 | d1 ≠ d2 ∧ d2 = d3 ∧ d3 = d4 | `"2555"` | ValueError |
| L5 | d1 ≠ d2 ∧ d2 = d3 ∧ d3 ≠ d4 | `"2558"` | goes on to C7 |
| L6 | d1 ≠ d2 ∧ d2 ≠ d3 ∧ d3 = d4 | `"2855"` | goes on to C7 |
| L7 | d1 ≠ d2 ∧ d2 ≠ d3 ∧ d3 ≠ d4 | `"2580"` | goes on to C7 |

The tests are in `test_create_pin.py`, one for each path.
