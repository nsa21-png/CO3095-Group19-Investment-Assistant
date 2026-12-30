# RHEMA-05: symbolic execution of load_pin

The path, and what the file holds, start as symbols instead of values. Each decision adds a constraint to the path condition (PC). A file is then chosen by hand that satisfies the PC.

## Decisions

| Decision | Condition |
|---|---|
| C1 | `not os.path.exists(path)` |
| C2 | `json.load(file) raises ValueError` |
| C3 | `not isinstance(record, dict)` |
| C4 | `set(record) != RECORD_KEYS` |

There are 5 possible paths, and all five are tested.

## Symbolic tree

```mermaid
flowchart TD
    S(["load_pin"]) --> C1
    C1{{"C1: not os.path.exists(path)"}}
    C1 -- true --> P1["P1: None"]
    C1 -- false --> C2
    C2{{"C2: json.load(file) raises ValueError"}}
    C2 -- true --> P2["P2: ValueError"]
    C2 -- false --> C3
    C3{{"C3: not isinstance(record, dict)"}}
    C3 -- true --> P3["P3: ValueError"]
    C3 -- false --> C4
    C4{{"C4: set(record) != RECORD_KEYS"}}
    C4 -- true --> P4["P4: ValueError"]
    C4 -- false --> P5
    P5["P5: the record"]
```

## Path conditions and test files

¬ means the decision is false.

| Path | Path condition | File that satisfies it | Expected result |
|---|---|---|---|
| P1 | C1 | no file | None |
| P2 | ¬C1 ∧ C2 | `not json` | ValueError |
| P3 | ¬C1 ∧ ¬C2 ∧ C3 | `[]` | ValueError |
| P4 | ¬C1 ∧ ¬C2 ∧ ¬C3 ∧ C4 | `{"salt": "ab"}` | ValueError |
| P5 | ¬C1 ∧ ¬C2 ∧ ¬C3 ∧ ¬C4 | the record made by `create_pin("2580", "2580")` | the same record |

The tests are in `test_load_pin.py`, one for each path.
