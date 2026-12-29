# DAVID-04 | Asset mix decision tree

Each path below has an input and an expected result in [the witness table](recommended_asset_mix.json).
The symbolic tests replay each path. The concolic tests also compare the actual
decision sequence to its parent up to the selected flip. For example, run 2
keeps the plain input from run 1 and switches C from true to false, reaching D.
Flip positions in this table start at 1. The JSON stores positions starting at zero.

## How the 39 paths arise

There are two ways to reach the level check, either directly or via a
consistent dictionary. Each way has 2 failing levels, 1 invalid budget type,
5 scalar paths and 11 list paths. A dictionary with inconsistent answers
adds one early exit. This gives 2 × (2 + 1 + 5 + 11) + 1 = 39.

Each scalar has two failure states and three possible remainder counts.
A sequence has one empty path and five possibilities for each of the first
two deposits at which the loop stops. For a longer list, repeat the deposit
check after each valid item. The tests model up to two visits to each loop
separately. Longer deposits are covered by the separate loop suite.

## Decisions in order

Read + as true and - as false. An invalid guard raises ValueError.

1. A checks for a dictionary. If true, B rejects an inconsistent profile.
2. C rejects a level of the wrong type. D rejects an unrecognised level after cleanup.
3. E wraps one number in a list. F rejects anything still outside list or tuple.
4. The first * asks whether a deposit remains. H rejects a failed currency
   conversion. Only if H is false can I reject zero. Otherwise add the
   deposit to the running total and repeat. The shared conversion helper
   has a separate tree with six leaves in the catalogue documentation.
5. The three categories have fixed weights. Floor each share in pennies.
   Their fractional parts sum to an integer from zero to two. The second *
   checks for another leftover penny. Assign these in descending fractional
   order, preserving the original category order for ties, then return.

The bound applies to explicit loop statements. The fixed dictionary
comprehensions, sorting and conversion internals are not additional
decisions in this model. All three risk levels use the same control flow.
The medium examples use 100, 1 and 2 pennies for zero, one and two
leftovers. Category and property tests check the separate weight values.

## Paths and concolic flips

| Run | Parent | Flip | Decision sequence | Outcome |
| --- | --- | --- | --- | --- |
| 1 | - | - | `A- C+` | ValueError |
| 2 | 1 | 2 | `A- C- D+` | ValueError |
| 3 | 2 | 3 | `A- C- D- E+ F- *+ H+` | ValueError |
| 4 | 3 | 7 | `A- C- D- E+ F- *+ H- I+` | ValueError |
| 5 | 4 | 8 | `A- C- D- E+ F- *+ H- I- *- *+ *-` | [1, 0, 0] pence |
| 6 | 5 | 11 | `A- C- D- E+ F- *+ H- I- *- *+ *+ *-` | [1, 1, 0] pence |
| 7 | 5 | 10 | `A- C- D- E+ F- *+ H- I- *- *-` | [40, 40, 20] pence |
| 8 | 3 | 4 | `A- C- D- E- F+` | ValueError |
| 9 | 8 | 5 | `A- C- D- E- F- *- *-` | [0, 0, 0] pence |
| 10 | 9 | 6 | `A- C- D- E- F- *+ H+` | ValueError |
| 11 | 10 | 7 | `A- C- D- E- F- *+ H- I+` | ValueError |
| 12 | 11 | 8 | `A- C- D- E- F- *+ H- I- *- *+ *-` | [1, 0, 0] pence |
| 13 | 12 | 11 | `A- C- D- E- F- *+ H- I- *- *+ *+ *-` | [1, 1, 0] pence |
| 14 | 12 | 10 | `A- C- D- E- F- *+ H- I- *- *-` | [40, 40, 20] pence |
| 15 | 12 | 9 | `A- C- D- E- F- *+ H- I- *+ H+` | ValueError |
| 16 | 15 | 10 | `A- C- D- E- F- *+ H- I- *+ H- I+` | ValueError |
| 17 | 16 | 11 | `A- C- D- E- F- *+ H- I- *+ H- I- *- *+ *-` | [41, 40, 20] pence |
| 18 | 17 | 14 | `A- C- D- E- F- *+ H- I- *+ H- I- *- *+ *+ *-` | [41, 41, 20] pence |
| 19 | 17 | 13 | `A- C- D- E- F- *+ H- I- *+ H- I- *- *-` | [80, 80, 40] pence |
| 20 | 1 | 1 | `A+ B+` | ValueError |
| 21 | 20 | 2 | `A+ B- C+` | ValueError |
| 22 | 21 | 3 | `A+ B- C- D+` | ValueError |
| 23 | 22 | 4 | `A+ B- C- D- E+ F- *+ H+` | ValueError |
| 24 | 23 | 8 | `A+ B- C- D- E+ F- *+ H- I+` | ValueError |
| 25 | 24 | 9 | `A+ B- C- D- E+ F- *+ H- I- *- *+ *-` | [1, 0, 0] pence |
| 26 | 25 | 12 | `A+ B- C- D- E+ F- *+ H- I- *- *+ *+ *-` | [1, 1, 0] pence |
| 27 | 25 | 11 | `A+ B- C- D- E+ F- *+ H- I- *- *-` | [40, 40, 20] pence |
| 28 | 23 | 5 | `A+ B- C- D- E- F+` | ValueError |
| 29 | 28 | 6 | `A+ B- C- D- E- F- *- *-` | [0, 0, 0] pence |
| 30 | 29 | 7 | `A+ B- C- D- E- F- *+ H+` | ValueError |
| 31 | 30 | 8 | `A+ B- C- D- E- F- *+ H- I+` | ValueError |
| 32 | 31 | 9 | `A+ B- C- D- E- F- *+ H- I- *- *+ *-` | [1, 0, 0] pence |
| 33 | 32 | 12 | `A+ B- C- D- E- F- *+ H- I- *- *+ *+ *-` | [1, 1, 0] pence |
| 34 | 32 | 11 | `A+ B- C- D- E- F- *+ H- I- *- *-` | [40, 40, 20] pence |
| 35 | 32 | 10 | `A+ B- C- D- E- F- *+ H- I- *+ H+` | ValueError |
| 36 | 35 | 11 | `A+ B- C- D- E- F- *+ H- I- *+ H- I+` | ValueError |
| 37 | 36 | 12 | `A+ B- C- D- E- F- *+ H- I- *+ H- I- *- *+ *-` | [41, 40, 20] pence |
| 38 | 37 | 15 | `A+ B- C- D- E- F- *+ H- I- *+ H- I- *- *+ *+ *-` | [41, 41, 20] pence |
| 39 | 37 | 14 | `A+ B- C- D- E- F- *+ H- I- *+ H- I- *- *-` | [80, 80, 40] pence |
