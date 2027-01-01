# DAVID-07 diversification score

The [drawn tree](diversification_score_tree.md) stops after one holding.
The [test inputs and results](diversification_score.json) below also exercise
a second holding. The input is a list of rows from the performance report.
The score measures the spread of value across symbols.

## Path conditions

A plus means true and a minus means false. Each asterisk asks whether
another holding is available. Invalid rows stop the calculation immediately.

* A rejects a container other than a list or tuple. B rejects an empty one.
* D rejects a row other than a dictionary. E requires a text symbol and
  F checks the cleaned symbol against the portfolio rules.
* G rejects an invalid monetary value. H skips a zero value. A positive
  value contributes to the running total for that symbol.
* I checks whether all rows were skipped. A positive total allows a score.

With one row there are two input errors, four row errors, one zero total
and one successful return. Only a zero or a positive row can lead to a
second visit. Each permits four errors and two normal loop exits, giving
8 + 2 × 6 = 20 paths. Combining equal symbols and testing the largest
share use expressions without further control flow. The condition and
boundary tests check the majority flag separately.

The first run is the seed. Each later run keeps its parent's decisions
until the indicated flip. Positions below start at one. The JSON uses zero.

| Run | Parent | Flip | Decisions | Result |
| --- | --- | --- | --- | --- |
| 1 | Seed | Seed | `A+` | ValueError |
| 2 | 1 | 1 | `A- B+` | ValueError |
| 3 | 2 | 2 | `A- B- *+ D+` | ValueError |
| 4 | 3 | 4 | `A- B- *+ D- E+` | ValueError |
| 5 | 4 | 5 | `A- B- *+ D- E- F+` | ValueError |
| 6 | 5 | 6 | `A- B- *+ D- E- F- G+` | ValueError |
| 7 | 6 | 7 | `A- B- *+ D- E- F- G- H+ *- I+` | ValueError |
| 8 | 7 | 8 | `A- B- *+ D- E- F- G- H- *- I-` | 0 points, Y at 100% |
| 9 | 7 | 9 | `A- B- *+ D- E- F- G- H+ *+ D+` | ValueError |
| 10 | 9 | 10 | `A- B- *+ D- E- F- G- H+ *+ D- E+` | ValueError |
| 11 | 10 | 11 | `A- B- *+ D- E- F- G- H+ *+ D- E- F+` | ValueError |
| 12 | 11 | 12 | `A- B- *+ D- E- F- G- H+ *+ D- E- F- G+` | ValueError |
| 13 | 12 | 13 | `A- B- *+ D- E- F- G- H+ *+ D- E- F- G- H+ *- I+` | ValueError |
| 14 | 13 | 14 | `A- B- *+ D- E- F- G- H+ *+ D- E- F- G- H- *- I-` | 0 points, Y at 100% |
| 15 | 8 | 9 | `A- B- *+ D- E- F- G- H- *+ D+` | ValueError |
| 16 | 15 | 10 | `A- B- *+ D- E- F- G- H- *+ D- E+` | ValueError |
| 17 | 16 | 11 | `A- B- *+ D- E- F- G- H- *+ D- E- F+` | ValueError |
| 18 | 17 | 12 | `A- B- *+ D- E- F- G- H- *+ D- E- F- G+` | ValueError |
| 19 | 18 | 13 | `A- B- *+ D- E- F- G- H- *+ D- E- F- G- H+ *- I-` | 0 points, X at 100% |
| 20 | 19 | 14 | `A- B- *+ D- E- F- G- H- *+ D- E- F- G- H- *- I-` | 37.5 points, Y at 75% |
