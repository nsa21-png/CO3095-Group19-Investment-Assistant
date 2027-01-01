# DAVID-09: Portfolio Text Report

## Symbolic execution

Loop exploration is bounded to two iterations.
The witnesses use concrete portfolio and path inputs.

## Condition key

| Label | Condition |
| --- | --- |
| A | `not isinstance(portfolio, Portfolio)` |
| B | `code == 'EMPTY_PORTFOLIO'` |
| C | `code != 'OK'` |
| D | `Loop: report['rows']` |
| E | `not row['priced']` |
| F | `report['gain_percent'] is not None` |
| G | `Loop: sorted(allocation.items())` |
| H | `report['value'] > 0` |
| I | `path is not None` |
| J | `not isinstance(path, str)` |
| K | `not path.strip()` |
| L | `destination.suffix.lower() != '.txt'` |

`+` means true; `-` means false.
`*+` means loop entry; `*-` means loop exit.

## Symbolic execution tree

```text
START
|-- A-
|   |-- B-
|   |   `-- C-
|   |       `-- *+
|   |           |-- E-
|   |           |   |-- *-
|   |           |   |   `-- F+
|   |           |   |       `-- *+
|   |           |   |           `-- H+
|   |           |   |               `-- *-
|   |           |   |                   |-- I-
|   |           |   |                   |   `-- Run 1: success
|   |           |   |                   `-- I+
|   |           |   |                       |-- J-
|   |           |   |                       |   |-- K-
|   |           |   |                       |   |   |-- L-
|   |           |   |                       |   |   |   |-- Run 2: success
|   |           |   |                       |   |   |   |-- Run 6: ValueError
|   |           |   |                       |   |   |   `-- Run 7: ValueError
|   |           |   |                       |   |   `-- L+
|   |           |   |                       |   |       `-- Run 5: ValueError
|   |           |   |                       |   `-- K+
|   |           |   |                       |       `-- Run 4: ValueError
|   |           |   |                       `-- J+
|   |           |   |                           `-- Run 3: ValueError
|   |           |   `-- *+
|   |           |       |-- E+
|   |           |       |   `-- *-
|   |           |       |       `-- F+
|   |           |       |           `-- *+
|   |           |       |               `-- H+
|   |           |       |                   `-- *+
|   |           |       |                       `-- H+
|   |           |       |                           `-- *-
|   |           |       |                               |-- I-
|   |           |       |                               |   `-- Run 30: success
|   |           |       |                               `-- I+
|   |           |       |                                   |-- J-
|   |           |       |                                   |   |-- K-
|   |           |       |                                   |   |   |-- L-
|   |           |       |                                   |   |   |   |-- Run 31: success
|   |           |       |                                   |   |   |   |-- Run 35: ValueError
|   |           |       |                                   |   |   |   `-- Run 36: ValueError
|   |           |       |                                   |   |   `-- L+
|   |           |       |                                   |   |       `-- Run 34: ValueError
|   |           |       |                                   |   `-- K+
|   |           |       |                                   |       `-- Run 33: ValueError
|   |           |       |                                   `-- J+
|   |           |       |                                       `-- Run 32: ValueError
|   |           |       `-- E-
|   |           |           `-- *-
|   |           |               `-- F+
|   |           |                   `-- *+
|   |           |                       `-- H+
|   |           |                           `-- *-
|   |           |                               |-- I-
|   |           |                               |   `-- Run 37: success
|   |           |                               `-- I+
|   |           |                                   |-- J-
|   |           |                                   |   |-- K-
|   |           |                                   |   |   |-- L-
|   |           |                                   |   |   |   |-- Run 38: success
|   |           |                                   |   |   |   |-- Run 42: ValueError
|   |           |                                   |   |   |   `-- Run 43: ValueError
|   |           |                                   |   |   `-- L+
|   |           |                                   |   |       `-- Run 41: ValueError
|   |           |                                   |   `-- K+
|   |           |                                   |       `-- Run 40: ValueError
|   |           |                                   `-- J+
|   |           |                                       `-- Run 39: ValueError
|   |           `-- E+
|   |               `-- *-
|   |                   |-- F+
|   |                   |   `-- *+
|   |                   |       `-- H+
|   |                   |           `-- *-
|   |                   |               |-- I-
|   |                   |               |   `-- Run 16: success
|   |                   |               `-- I+
|   |                   |                   |-- J-
|   |                   |                   |   |-- K-
|   |                   |                   |   |   |-- L-
|   |                   |                   |   |   |   |-- Run 17: success
|   |                   |                   |   |   |   |-- Run 21: ValueError
|   |                   |                   |   |   |   `-- Run 22: ValueError
|   |                   |                   |   |   `-- L+
|   |                   |                   |   |       `-- Run 20: ValueError
|   |                   |                   |   `-- K+
|   |                   |                   |       `-- Run 19: ValueError
|   |                   |                   `-- J+
|   |                   |                       `-- Run 18: ValueError
|   |                   `-- F-
|   |                       `-- *+
|   |                           `-- H-
|   |                               `-- *-
|   |                                   |-- I-
|   |                                   |   `-- Run 23: success
|   |                                   `-- I+
|   |                                       |-- J-
|   |                                       |   |-- K-
|   |                                       |   |   |-- L-
|   |                                       |   |   |   |-- Run 24: success
|   |                                       |   |   |   |-- Run 28: ValueError
|   |                                       |   |   |   `-- Run 29: ValueError
|   |                                       |   |   `-- L+
|   |                                       |   |       `-- Run 27: ValueError
|   |                                       |   `-- K+
|   |                                       |       `-- Run 26: ValueError
|   |                                       `-- J+
|   |                                           `-- Run 25: ValueError
|   `-- B+
|       |-- I-
|       |   `-- Run 8: success
|       `-- I+
|           |-- J-
|           |   |-- K-
|           |   |   |-- L-
|           |   |   |   |-- Run 9: success
|           |   |   |   |-- Run 13: ValueError
|           |   |   |   `-- Run 14: ValueError
|           |   |   `-- L+
|           |   |       `-- Run 12: ValueError
|           |   `-- K+
|           |       `-- Run 11: ValueError
|           `-- J+
|               `-- Run 10: ValueError
`-- A+
    `-- Run 15: ValueError
```

## Concolic execution

Run 1 starts with a valid priced portfolio.
Each subsequent run negates a decision from an earlier run.

### Run 1

- Portfolio: priced
- Destination: none
- Expected outcome: success
- Path: `A- B- C- *+ E- *- F+ *+ H+ *- I-`
- Initial valid input.

### Run 2

- Portfolio: priced
- Destination: valid
- Expected outcome: success
- Path: `A- B- C- *+ E- *- F+ *+ H+ *- I+ J- K- L-`
- Parent run: 1
- Negated decision: `I-` to `I+`
- Decision position: 11

### Run 3

- Portfolio: priced
- Destination: number
- Expected outcome: ValueError
- Path: `A- B- C- *+ E- *- F+ *+ H+ *- I+ J+`
- Parent run: 2
- Negated decision: `J-` to `J+`
- Decision position: 12

### Run 4

- Portfolio: priced
- Destination: blank
- Expected outcome: ValueError
- Path: `A- B- C- *+ E- *- F+ *+ H+ *- I+ J- K+`
- Parent run: 2
- Negated decision: `K-` to `K+`
- Decision position: 13

### Run 5

- Portfolio: priced
- Destination: extension
- Expected outcome: ValueError
- Path: `A- B- C- *+ E- *- F+ *+ H+ *- I+ J- K- L+`
- Parent run: 2
- Negated decision: `L-` to `L+`
- Decision position: 14

### Run 6

- Portfolio: priced
- Destination: existing
- Expected outcome: ValueError
- Path: `A- B- C- *+ E- *- F+ *+ H+ *- I+ J- K- L-`
- Parent run: 5
- Negated decision: `L+` to `L-`
- Decision position: 14

### Run 7

- Portfolio: priced
- Destination: missing
- Expected outcome: ValueError
- Path: `A- B- C- *+ E- *- F+ *+ H+ *- I+ J- K- L-`
- Parent run: 5
- Negated decision: `L+` to `L-`
- Decision position: 14

### Run 8

- Portfolio: empty
- Destination: none
- Expected outcome: success
- Path: `A- B+ I-`
- Parent run: 7
- Negated decision: `B-` to `B+`
- Decision position: 2

### Run 9

- Portfolio: empty
- Destination: valid
- Expected outcome: success
- Path: `A- B+ I+ J- K- L-`
- Parent run: 8
- Negated decision: `I-` to `I+`
- Decision position: 3

### Run 10

- Portfolio: empty
- Destination: number
- Expected outcome: ValueError
- Path: `A- B+ I+ J+`
- Parent run: 9
- Negated decision: `J-` to `J+`
- Decision position: 4

### Run 11

- Portfolio: empty
- Destination: blank
- Expected outcome: ValueError
- Path: `A- B+ I+ J- K+`
- Parent run: 9
- Negated decision: `K-` to `K+`
- Decision position: 5

### Run 12

- Portfolio: empty
- Destination: extension
- Expected outcome: ValueError
- Path: `A- B+ I+ J- K- L+`
- Parent run: 9
- Negated decision: `L-` to `L+`
- Decision position: 6

### Run 13

- Portfolio: empty
- Destination: existing
- Expected outcome: ValueError
- Path: `A- B+ I+ J- K- L-`
- Parent run: 12
- Negated decision: `L+` to `L-`
- Decision position: 6

### Run 14

- Portfolio: empty
- Destination: missing
- Expected outcome: ValueError
- Path: `A- B+ I+ J- K- L-`
- Parent run: 12
- Negated decision: `L+` to `L-`
- Decision position: 6

### Run 15

- Portfolio: invalid
- Destination: none
- Expected outcome: ValueError
- Path: `A+`
- Parent run: 14
- Negated decision: `A-` to `A+`
- Decision position: 1

### Run 16

- Portfolio: unpriced
- Destination: none
- Expected outcome: success
- Path: `A- B- C- *+ E+ *- F+ *+ H+ *- I-`
- Parent run: 7
- Negated decision: `E-` to `E+`
- Decision position: 5

### Run 17

- Portfolio: unpriced
- Destination: valid
- Expected outcome: success
- Path: `A- B- C- *+ E+ *- F+ *+ H+ *- I+ J- K- L-`
- Parent run: 16
- Negated decision: `I-` to `I+`
- Decision position: 11

### Run 18

- Portfolio: unpriced
- Destination: number
- Expected outcome: ValueError
- Path: `A- B- C- *+ E+ *- F+ *+ H+ *- I+ J+`
- Parent run: 17
- Negated decision: `J-` to `J+`
- Decision position: 12

### Run 19

- Portfolio: unpriced
- Destination: blank
- Expected outcome: ValueError
- Path: `A- B- C- *+ E+ *- F+ *+ H+ *- I+ J- K+`
- Parent run: 17
- Negated decision: `K-` to `K+`
- Decision position: 13

### Run 20

- Portfolio: unpriced
- Destination: extension
- Expected outcome: ValueError
- Path: `A- B- C- *+ E+ *- F+ *+ H+ *- I+ J- K- L+`
- Parent run: 17
- Negated decision: `L-` to `L+`
- Decision position: 14

### Run 21

- Portfolio: unpriced
- Destination: existing
- Expected outcome: ValueError
- Path: `A- B- C- *+ E+ *- F+ *+ H+ *- I+ J- K- L-`
- Parent run: 20
- Negated decision: `L+` to `L-`
- Decision position: 14

### Run 22

- Portfolio: unpriced
- Destination: missing
- Expected outcome: ValueError
- Path: `A- B- C- *+ E+ *- F+ *+ H+ *- I+ J- K- L-`
- Parent run: 20
- Negated decision: `L+` to `L-`
- Decision position: 14

### Run 23

- Portfolio: zero
- Destination: none
- Expected outcome: success
- Path: `A- B- C- *+ E+ *- F- *+ H- *- I-`
- Parent run: 22
- Negated decision: `F+` to `F-`
- Decision position: 7

### Run 24

- Portfolio: zero
- Destination: valid
- Expected outcome: success
- Path: `A- B- C- *+ E+ *- F- *+ H- *- I+ J- K- L-`
- Parent run: 23
- Negated decision: `I-` to `I+`
- Decision position: 11

### Run 25

- Portfolio: zero
- Destination: number
- Expected outcome: ValueError
- Path: `A- B- C- *+ E+ *- F- *+ H- *- I+ J+`
- Parent run: 24
- Negated decision: `J-` to `J+`
- Decision position: 12

### Run 26

- Portfolio: zero
- Destination: blank
- Expected outcome: ValueError
- Path: `A- B- C- *+ E+ *- F- *+ H- *- I+ J- K+`
- Parent run: 24
- Negated decision: `K-` to `K+`
- Decision position: 13

### Run 27

- Portfolio: zero
- Destination: extension
- Expected outcome: ValueError
- Path: `A- B- C- *+ E+ *- F- *+ H- *- I+ J- K- L+`
- Parent run: 24
- Negated decision: `L-` to `L+`
- Decision position: 14

### Run 28

- Portfolio: zero
- Destination: existing
- Expected outcome: ValueError
- Path: `A- B- C- *+ E+ *- F- *+ H- *- I+ J- K- L-`
- Parent run: 27
- Negated decision: `L+` to `L-`
- Decision position: 14

### Run 29

- Portfolio: zero
- Destination: missing
- Expected outcome: ValueError
- Path: `A- B- C- *+ E+ *- F- *+ H- *- I+ J- K- L-`
- Parent run: 27
- Negated decision: `L+` to `L-`
- Decision position: 14

### Run 30

- Portfolio: mixed
- Destination: none
- Expected outcome: success
- Path: `A- B- C- *+ E- *+ E+ *- F+ *+ H+ *+ H+ *- I-`
- Parent run: 7
- Negated decision: `*-` to `*+`
- Decision position: 6

### Run 31

- Portfolio: mixed
- Destination: valid
- Expected outcome: success
- Path: `A- B- C- *+ E- *+ E+ *- F+ *+ H+ *+ H+ *- I+ J- K- L-`
- Parent run: 30
- Negated decision: `I-` to `I+`
- Decision position: 15

### Run 32

- Portfolio: mixed
- Destination: number
- Expected outcome: ValueError
- Path: `A- B- C- *+ E- *+ E+ *- F+ *+ H+ *+ H+ *- I+ J+`
- Parent run: 31
- Negated decision: `J-` to `J+`
- Decision position: 16

### Run 33

- Portfolio: mixed
- Destination: blank
- Expected outcome: ValueError
- Path: `A- B- C- *+ E- *+ E+ *- F+ *+ H+ *+ H+ *- I+ J- K+`
- Parent run: 31
- Negated decision: `K-` to `K+`
- Decision position: 17

### Run 34

- Portfolio: mixed
- Destination: extension
- Expected outcome: ValueError
- Path: `A- B- C- *+ E- *+ E+ *- F+ *+ H+ *+ H+ *- I+ J- K- L+`
- Parent run: 31
- Negated decision: `L-` to `L+`
- Decision position: 18

### Run 35

- Portfolio: mixed
- Destination: existing
- Expected outcome: ValueError
- Path: `A- B- C- *+ E- *+ E+ *- F+ *+ H+ *+ H+ *- I+ J- K- L-`
- Parent run: 34
- Negated decision: `L+` to `L-`
- Decision position: 18

### Run 36

- Portfolio: mixed
- Destination: missing
- Expected outcome: ValueError
- Path: `A- B- C- *+ E- *+ E+ *- F+ *+ H+ *+ H+ *- I+ J- K- L-`
- Parent run: 34
- Negated decision: `L+` to `L-`
- Decision position: 18

### Run 37

- Portfolio: two
- Destination: none
- Expected outcome: success
- Path: `A- B- C- *+ E- *+ E- *- F+ *+ H+ *- I-`
- Parent run: 36
- Negated decision: `E+` to `E-`
- Decision position: 7

### Run 38

- Portfolio: two
- Destination: valid
- Expected outcome: success
- Path: `A- B- C- *+ E- *+ E- *- F+ *+ H+ *- I+ J- K- L-`
- Parent run: 37
- Negated decision: `I-` to `I+`
- Decision position: 13

### Run 39

- Portfolio: two
- Destination: number
- Expected outcome: ValueError
- Path: `A- B- C- *+ E- *+ E- *- F+ *+ H+ *- I+ J+`
- Parent run: 38
- Negated decision: `J-` to `J+`
- Decision position: 14

### Run 40

- Portfolio: two
- Destination: blank
- Expected outcome: ValueError
- Path: `A- B- C- *+ E- *+ E- *- F+ *+ H+ *- I+ J- K+`
- Parent run: 38
- Negated decision: `K-` to `K+`
- Decision position: 15

### Run 41

- Portfolio: two
- Destination: extension
- Expected outcome: ValueError
- Path: `A- B- C- *+ E- *+ E- *- F+ *+ H+ *- I+ J- K- L+`
- Parent run: 38
- Negated decision: `L-` to `L+`
- Decision position: 16

### Run 42

- Portfolio: two
- Destination: existing
- Expected outcome: ValueError
- Path: `A- B- C- *+ E- *+ E- *- F+ *+ H+ *- I+ J- K- L-`
- Parent run: 41
- Negated decision: `L+` to `L-`
- Decision position: 16

### Run 43

- Portfolio: two
- Destination: missing
- Expected outcome: ValueError
- Path: `A- B- C- *+ E- *+ E- *- F+ *+ H+ *- I+ J- K- L-`
- Parent run: 41
- Negated decision: `L+` to `L-`
- Decision position: 16

## Limitations and infeasible paths

- C+ is infeasible under the normal portfolio API:
  valid portfolios return OK or EMPTY_PORTFOLIO.
- An empty portfolio bypasses both report loops.
- Exception handlers are not separately instrumented.
- Existing files and missing directories are distinguished
  by their expected exception messages.
- These are bounded concrete witnesses, not a proof of
  exhaustive symbolic coverage.
