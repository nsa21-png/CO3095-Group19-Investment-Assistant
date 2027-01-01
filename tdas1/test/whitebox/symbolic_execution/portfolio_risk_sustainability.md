# DAVID-08: Symbolic execution and concolic testing

## Condition key

- A: Holdings is not a list or tuple.
- B (*): Holdings loop.
- C: Holding is not a list or tuple.
- D: Holding length is not two.
- E: Asset type is not a string.
- F: Asset type is not recognised.
- G: Amount is invalid.
- H: Amount equals zero.
- I: Total portfolio value equals zero.
- J: Portfolio is suitable.

+ means true; - means false.
The loop is bounded to two holdings.
Profile validation is delegated to recommended_asset_mix.

## Symbolic tree

```text
Start
|-- A-
|   |-- *+
|   |   |-- C-
|   |   |   |-- D-
|   |   |   |   |-- E-
|   |   |   |   |   |-- F-
|   |   |   |   |   |   |-- G-
|   |   |   |   |   |   |   |-- H-
|   |   |   |   |   |   |   |   |-- *-
|   |   |   |   |   |   |   |   |   `-- I-
|   |   |   |   |   |   |   |   |       |-- J+
|   |   |   |   |   |   |   |   |       |   `-- Path 1
|   |   |   |   |   |   |   |   |       `-- J-
|   |   |   |   |   |   |   |   |           `-- Path 10
|   |   |   |   |   |   |   |   `-- *+
|   |   |   |   |   |   |   |       |-- C-
|   |   |   |   |   |   |   |       |   |-- D-
|   |   |   |   |   |   |   |       |   |   |-- E-
|   |   |   |   |   |   |   |       |   |   |   |-- F-
|   |   |   |   |   |   |   |       |   |   |   |   |-- G-
|   |   |   |   |   |   |   |       |   |   |   |   |   |-- H-
|   |   |   |   |   |   |   |       |   |   |   |   |   |   `-- *-
|   |   |   |   |   |   |   |       |   |   |   |   |   |       `-- I-
|   |   |   |   |   |   |   |       |   |   |   |   |   |           |-- J-
|   |   |   |   |   |   |   |       |   |   |   |   |   |           |   `-- Path 12
|   |   |   |   |   |   |   |       |   |   |   |   |   |           `-- J+
|   |   |   |   |   |   |   |       |   |   |   |   |   |               `-- Path 26
|   |   |   |   |   |   |   |       |   |   |   |   |   `-- H+
|   |   |   |   |   |   |   |       |   |   |   |   |       `-- *-
|   |   |   |   |   |   |   |       |   |   |   |   |           `-- I-
|   |   |   |   |   |   |   |       |   |   |   |   |               |-- J+
|   |   |   |   |   |   |   |       |   |   |   |   |               |   `-- Path 25
|   |   |   |   |   |   |   |       |   |   |   |   |               `-- J-
|   |   |   |   |   |   |   |       |   |   |   |   |                   `-- Path 27
|   |   |   |   |   |   |   |       |   |   |   |   `-- G+
|   |   |   |   |   |   |   |       |   |   |   |       `-- Path 24
|   |   |   |   |   |   |   |       |   |   |   `-- F+
|   |   |   |   |   |   |   |       |   |   |       `-- Path 13
|   |   |   |   |   |   |   |       |   |   `-- E+
|   |   |   |   |   |   |   |       |   |       `-- Path 23
|   |   |   |   |   |   |   |       |   `-- D+
|   |   |   |   |   |   |   |       |       `-- Path 22
|   |   |   |   |   |   |   |       `-- C+
|   |   |   |   |   |   |   |           `-- Path 21
|   |   |   |   |   |   |   `-- H+
|   |   |   |   |   |   |       |-- *-
|   |   |   |   |   |   |       |   `-- I+
|   |   |   |   |   |   |       |       `-- Path 9
|   |   |   |   |   |   |       `-- *+
|   |   |   |   |   |   |           |-- C-
|   |   |   |   |   |   |           |   |-- D-
|   |   |   |   |   |   |           |   |   |-- E-
|   |   |   |   |   |   |           |   |   |   |-- F-
|   |   |   |   |   |   |           |   |   |   |   |-- G-
|   |   |   |   |   |   |           |   |   |   |   |   |-- H-
|   |   |   |   |   |   |           |   |   |   |   |   |   `-- *-
|   |   |   |   |   |   |           |   |   |   |   |   |       `-- I-
|   |   |   |   |   |   |           |   |   |   |   |   |           |-- J+
|   |   |   |   |   |   |           |   |   |   |   |   |           |   `-- Path 11
|   |   |   |   |   |   |           |   |   |   |   |   |           `-- J-
|   |   |   |   |   |   |           |   |   |   |   |   |               `-- Path 20
|   |   |   |   |   |   |           |   |   |   |   |   `-- H+
|   |   |   |   |   |   |           |   |   |   |   |       `-- *-
|   |   |   |   |   |   |           |   |   |   |   |           `-- I+
|   |   |   |   |   |   |           |   |   |   |   |               `-- Path 19
|   |   |   |   |   |   |           |   |   |   |   `-- G+
|   |   |   |   |   |   |           |   |   |   |       `-- Path 18
|   |   |   |   |   |   |           |   |   |   `-- F+
|   |   |   |   |   |   |           |   |   |       `-- Path 17
|   |   |   |   |   |   |           |   |   `-- E+
|   |   |   |   |   |   |           |   |       `-- Path 16
|   |   |   |   |   |   |           |   `-- D+
|   |   |   |   |   |   |           |       `-- Path 15
|   |   |   |   |   |   |           `-- C+
|   |   |   |   |   |   |               `-- Path 14
|   |   |   |   |   |   `-- G+
|   |   |   |   |   |       `-- Path 8
|   |   |   |   |   `-- F+
|   |   |   |   |       `-- Path 7
|   |   |   |   `-- E+
|   |   |   |       `-- Path 6
|   |   |   `-- D+
|   |   |       `-- Path 5
|   |   `-- C+
|   |       `-- Path 4
|   `-- *-
|       `-- I+
|           `-- Path 3
`-- A+
    `-- Path 2
```

## Concolic executions

### Run 1

- Input: `[[['cash', 1]], 'low']`
- Parent: None
- Negated condition index: -1
- Route:

```text
A- *+ C- D- E- F- G- H- *- I- J+
```

- Expected:

```json
{
  "level": "low",
  "score": 0,
  "limit": 35,
  "suitable": true,
  "status": "within_profile"
}
```

### Run 2

- Input: `[None, 'low']`
- Parent: 1
- Negated condition index: 0
- Route:

```text
A+
```

- Expected:

```json
"ValueError"
```

### Run 3

- Input: `[[], 'low']`
- Parent: 1
- Negated condition index: 1
- Route:

```text
A- *- I+
```

- Expected:

```json
"ValueError"
```

### Run 4

- Input: `[[None], 'low']`
- Parent: 1
- Negated condition index: 2
- Route:

```text
A- *+ C+
```

- Expected:

```json
"ValueError"
```

### Run 5

- Input: `[[[]], 'low']`
- Parent: 1
- Negated condition index: 3
- Route:

```text
A- *+ C- D+
```

- Expected:

```json
"ValueError"
```

### Run 6

- Input: `[[[1, 1]], 'low']`
- Parent: 1
- Negated condition index: 4
- Route:

```text
A- *+ C- D- E+
```

- Expected:

```json
"ValueError"
```

### Run 7

- Input: `[[['bad', 1]], 'low']`
- Parent: 1
- Negated condition index: 5
- Route:

```text
A- *+ C- D- E- F+
```

- Expected:

```json
"ValueError"
```

### Run 8

- Input: `[[['cash', -1]], 'low']`
- Parent: 1
- Negated condition index: 6
- Route:

```text
A- *+ C- D- E- F- G+
```

- Expected:

```json
"ValueError"
```

### Run 9

- Input: `[[['cash', 0]], 'low']`
- Parent: 1
- Negated condition index: 7
- Route:

```text
A- *+ C- D- E- F- G- H+ *- I+
```

- Expected:

```json
"ValueError"
```

### Run 10

- Input: `[[['stock', 1]], 'low']`
- Parent: 1
- Negated condition index: 10
- Route:

```text
A- *+ C- D- E- F- G- H- *- I- J-
```

- Expected:

```json
{
  "level": "low",
  "score": 200,
  "limit": 35,
  "suitable": false,
  "status": "above_profile"
}
```

### Run 11

- Input: `[[['cash', 0], ['cash', 1]], 'low']`
- Parent: 9
- Negated condition index: 8
- Route:

```text
A- *+ C- D- E- F- G- H+ *+ C- D- E- F- G- H- *- I- J+
```

- Expected:

```json
{
  "level": "low",
  "score": 0,
  "limit": 35,
  "suitable": true,
  "status": "within_profile"
}
```

### Run 12

- Input: `[[['cash', 1], ['stock', 1]], 'low']`
- Parent: 10
- Negated condition index: 8
- Route:

```text
A- *+ C- D- E- F- G- H- *+ C- D- E- F- G- H- *- I- J-
```

- Expected:

```json
{
  "level": "low",
  "score": 100,
  "limit": 35,
  "suitable": false,
  "status": "above_profile"
}
```

### Run 13

- Input: `[[['cash', 1], ['bad', 1]], 'low']`
- Parent: 12
- Negated condition index: 12
- Route:

```text
A- *+ C- D- E- F- G- H- *+ C- D- E- F+
```

- Expected:

```json
"ValueError"
```

### Run 14

- Input: `[[['cash', 0], None], 'low']`
- Parent: 11
- Negated condition index: 9
- Route:

```text
A- *+ C- D- E- F- G- H+ *+ C+
```

- Expected:

```json
"ValueError"
```

### Run 15

- Input: `[[['cash', 0], []], 'low']`
- Parent: 11
- Negated condition index: 10
- Route:

```text
A- *+ C- D- E- F- G- H+ *+ C- D+
```

- Expected:

```json
"ValueError"
```

### Run 16

- Input: `[[['cash', 0], [1, 1]], 'low']`
- Parent: 11
- Negated condition index: 11
- Route:

```text
A- *+ C- D- E- F- G- H+ *+ C- D- E+
```

- Expected:

```json
"ValueError"
```

### Run 17

- Input: `[[['cash', 0], ['bad', 1]], 'low']`
- Parent: 11
- Negated condition index: 12
- Route:

```text
A- *+ C- D- E- F- G- H+ *+ C- D- E- F+
```

- Expected:

```json
"ValueError"
```

### Run 18

- Input: `[[['cash', 0], ['cash', -1]], 'low']`
- Parent: 11
- Negated condition index: 13
- Route:

```text
A- *+ C- D- E- F- G- H+ *+ C- D- E- F- G+
```

- Expected:

```json
"ValueError"
```

### Run 19

- Input: `[[['cash', 0], ['cash', 0]], 'low']`
- Parent: 11
- Negated condition index: 14
- Route:

```text
A- *+ C- D- E- F- G- H+ *+ C- D- E- F- G- H+ *- I+
```

- Expected:

```json
"ValueError"
```

### Run 20

- Input: `[[['cash', 0], ['stock', 1]], 'low']`
- Parent: 11
- Negated condition index: 17
- Route:

```text
A- *+ C- D- E- F- G- H+ *+ C- D- E- F- G- H- *- I- J-
```

- Expected:

```json
{
  "level": "low",
  "score": 200.0,
  "limit": 35,
  "suitable": false,
  "status": "above_profile"
}
```

### Run 21

- Input: `[[['cash', 1], None], 'low']`
- Parent: 13
- Negated condition index: 9
- Route:

```text
A- *+ C- D- E- F- G- H- *+ C+
```

- Expected:

```json
"ValueError"
```

### Run 22

- Input: `[[['cash', 1], []], 'low']`
- Parent: 13
- Negated condition index: 10
- Route:

```text
A- *+ C- D- E- F- G- H- *+ C- D+
```

- Expected:

```json
"ValueError"
```

### Run 23

- Input: `[[['cash', 1], [1, 1]], 'low']`
- Parent: 13
- Negated condition index: 11
- Route:

```text
A- *+ C- D- E- F- G- H- *+ C- D- E+
```

- Expected:

```json
"ValueError"
```

### Run 24

- Input: `[[['cash', 1], ['cash', -1]], 'low']`
- Parent: 12
- Negated condition index: 13
- Route:

```text
A- *+ C- D- E- F- G- H- *+ C- D- E- F- G+
```

- Expected:

```json
"ValueError"
```

### Run 25

- Input: `[[['cash', 1], ['cash', 0]], 'low']`
- Parent: 12
- Negated condition index: 14
- Route:

```text
A- *+ C- D- E- F- G- H- *+ C- D- E- F- G- H+ *- I- J+
```

- Expected:

```json
{
  "level": "low",
  "score": 0.0,
  "limit": 35,
  "suitable": true,
  "status": "within_profile"
}
```

### Run 26

- Input: `[[['cash', 1], ['cash', 1]], 'low']`
- Parent: 12
- Negated condition index: 17
- Route:

```text
A- *+ C- D- E- F- G- H- *+ C- D- E- F- G- H- *- I- J+
```

- Expected:

```json
{
  "level": "low",
  "score": 0.0,
  "limit": 35,
  "suitable": true,
  "status": "within_profile"
}
```

### Run 27

- Input: `[[['stock', 1], ['cash', 0]], 'low']`
- Parent: 25
- Negated condition index: 17
- Route:

```text
A- *+ C- D- E- F- G- H- *+ C- D- E- F- G- H+ *- I- J-
```

- Expected:

```json
{
  "level": "low",
  "score": 200.0,
  "limit": 35,
  "suitable": false,
  "status": "above_profile"
}
```
