# RHEMA-05: symbolic execution of log_in

Every parameter starts as a symbol with its own name instead of a value. Each decision adds a constraint to the path condition (PC). An input is then chosen by hand that satisfies the PC.

## Step 1: input checks

| Constraint | Condition |
|---|---|
| C1 | `not isinstance(pin, str)` |

A loop is treated by the condition that decides its result, so paths that differ only in the number of repeats are grouped. The loop tests cover the repeats.

```mermaid
flowchart TD
    S(["log_in"])
    S --> C1
    C1{{"C1: not isinstance(pin, str)"}}
    C1 -- true --> P1["P1: ValueError"]
    C1 -- false --> V
    V(["input is valid"])
```

"valid" below means that all of these are false: ¬C1 ∧ … ∧ ¬C1.

## Step 2: decisions for a valid input

| Decision | Condition |
|---|---|
| D1 | `now < locked_until` |
| D2 | `locked_until > 0` |
| D3 | `the PIN matches` |
| D4 | `failed + 1 >= 3` |

`locked_until` and `failed` come from `record`. `RECORD` in the inputs below is the record made by `create_pin("2580", "2580")`, so the right PIN is 2580.

If D2 is true, a lock has finished and `failed` goes back to 0. One wrong PIN then cannot reach the limit of 3, so D4 would always be false there and is left out.

There are 6 possible valid paths, and all six are tested.

Each box is one decision, in the order the code makes it. The same decision can appear in more than one place, because it is reached by different paths.

```mermaid
flowchart TD
    V(["input is valid"]) --> N1
    N1{{"D1: now &lt; locked_until"}}
    P2["P2: locked, attempts left 0"]
    N1 -- true --> P2
    N2{{"D2: locked_until &gt; 0"}}
    N3{{"D3: the PIN matches"}}
    P3["P3: ok, attempts left 3"]
    N3 -- true --> P3
    P4["P4: wrong, attempts left 2"]
    N3 -- false --> P4
    N2 -- true --> N3
    N4{{"D3: the PIN matches"}}
    P5["P5: ok, attempts left 3"]
    N4 -- true --> P5
    N5{{"D4: failed + 1 &gt;= 3"}}
    P6["P6: locked, attempts left 0"]
    N5 -- true --> P6
    P7["P7: wrong, attempts left 2"]
    N5 -- false --> P7
    N4 -- false --> N5
    N2 -- false --> N4
    N1 -- false --> N2
```

## Path conditions and test inputs

¬ means the decision is false. Inputs not mentioned keep the seed values:

| Input | Value |
|---|---|
| record | `RECORD` |
| pin | `"2580"` |
| now | `1000` |

| Path | Path condition | Input that satisfies it | Expected result |
|---|---|---|---|
| P1 | C1 | `pin = 2580` | ValueError |
| P2 | valid ∧ D1 | `record = {**RECORD, "failed": 3, "locked_until": 1001}` | status locked, attempts left 0, failed 3, locked until 1001 |
| P3 | valid ∧ ¬D1 ∧ D2 ∧ D3 | `record = {**RECORD, "failed": 3, "locked_until": 900}` | status ok, attempts left 3, failed 0, locked until 0 |
| P4 | valid ∧ ¬D1 ∧ D2 ∧ ¬D3 | `pin = "0852", record = {**RECORD, "failed": 3, "locked_until": 900}` | status wrong, attempts left 2, failed 1, locked until 0 |
| P5 | valid ∧ ¬D1 ∧ ¬D2 ∧ D3 | `seed input` | status ok, attempts left 3, failed 0, locked until 0 |
| P6 | valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ D4 | `pin = "0852", record = {**RECORD, "failed": 2, "locked_until": 0}` | status locked, attempts left 0, failed 3, locked until 1300 |
| P7 | valid ∧ ¬D1 ∧ ¬D2 ∧ ¬D3 ∧ ¬D4 | `pin = "0852"` | status wrong, attempts left 2, failed 1, locked until 0 |

The tests are in `test_log_in.py`, one for each path.
