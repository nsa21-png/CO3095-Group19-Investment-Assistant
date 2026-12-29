# price_alerts • symbolic path tree

Partition a rule by unknown code, invalid direction, invalid target,
invalid price or valid comparison. At price 2 the targets 1, 2 and 3
cover both directions and equality. Repeated hits of the same rule
exercise deduplication. Two distinct thresholds can trigger in each
direction, covering two distinct hits.

The bound is zero, one or two iterations. This covers every feasible
decision sequence within that bound for well-shaped records and rules.
Malformed containers, missing keys and external exceptions are outside
the model. Longer lists have unboundedly many paths. After a successful
iteration, repeat from * with the updated accumulator. A failed guard
ends the path. The price helper is analysed separately where used.

## Predicate key

- `*` means `loop has another item`
- `B` means `code not in catalogue`
- `C` means `direction not in ('up', 'down')`
- `D` means `target is None`
- `E` means `price is None`
- `F` means `direction == 'up'`
- `G` means `price < target`
- `H` means `price > target`
- `I` means `rule not in seen`

## Recursive decision tree for arbitrary length

Start with empty hits and seen. At exhaustion return hits.

* On a new rule B, C, D or E true raises ValueError at the first failure.
* F true checks G, otherwise check H. A true comparison skips the rule.
* For a hit, I true adds the normalised rule to seen and appends the
  original tuple. I false leaves both accumulators unchanged.
* Every successful or skipped iteration returns to the loop guard.

An identical hit always has the same direction and amount in this
snapshot. A duplicate is feasible only after inserting that rule.

## Amount subtree

At each price conversion use the following complete ordered subtree.
A means unsupported type, B non-finite, C negative, D exponent below
minus two, E nonzero digit beyond pennies. Stop at the first leaf.
Combine its outcome with the calling predicate. Each leaf has a witness
in test_pound_partitions. The helper paths are counted separately from
the caller, without multiplying identical caller outcomes.

| Path | Example | Result |
| --- | --- | --- |
| A+ | False | invalid |
| A− B+ | infinity | invalid |
| A− B− C+ | -1 | invalid |
| A− B− C− D− | 9.99 | valid |
| A− B− C− D+ E+ | 9.991 | invalid |
| A− B− C− D+ E− | Decimal("9.990") | valid |


## Tree in root-to-leaf form

A plus means true and a minus means false. Read each conjunction from
left to right. Repeated predicates refer to successive iterations.
Common prefixes are shared nodes. Short-circuited predicates are omitted.
The numbered witness inputs and expected results are in the adjacent JSON.
Each leaf is also a concolic run. Starting with the first witness, retain
the prefix before the indicated decision of the parent, negate it and
solve the suffix with the representative partitions above. Only feasible
flips within the bound are listed. Position counts from 1.

| Run | Parent | Flip position | Path constraint | Result |
| --- | --- | --- | --- | --- |
| 1 | – | – | `*+ B+` | `ValueError` |
| 2 | 1 | 2 | `*+ B- C+` | `ValueError` |
| 3 | 2 | 3 | `*+ B- C- D+` | `ValueError` |
| 4 | 3 | 4 | `*+ B- C- D- E+` | `ValueError` |
| 5 | 4 | 5 | `*+ B- C- D- E- F+ G+ *+ B+` | `ValueError` |
| 6 | 5 | 9 | `*+ B- C- D- E- F+ G+ *+ B- C+` | `ValueError` |
| 7 | 6 | 10 | `*+ B- C- D- E- F+ G+ *+ B- C- D+` | `ValueError` |
| 8 | 7 | 11 | `*+ B- C- D- E- F+ G+ *+ B- C- D- E+` | `ValueError` |
| 9 | 8 | 12 | `*+ B- C- D- E- F+ G+ *+ B- C- D- E- F+ G+ *-` | `[]` |
| 10 | 9 | 14 | `*+ B- C- D- E- F+ G+ *+ B- C- D- E- F+ G- I+ *-` | `[('A', 'up', 1)]` |
| 11 | 9 | 13 | `*+ B- C- D- E- F+ G+ *+ B- C- D- E- F- H+ *-` | `[]` |
| 12 | 11 | 14 | `*+ B- C- D- E- F+ G+ *+ B- C- D- E- F- H- I+ *-` | `[('A', 'down', 2)]` |
| 13 | 5 | 8 | `*+ B- C- D- E- F+ G+ *-` | `[]` |
| 14 | 5 | 7 | `*+ B- C- D- E- F+ G- I+ *+ B+` | `ValueError` |
| 15 | 14 | 10 | `*+ B- C- D- E- F+ G- I+ *+ B- C+` | `ValueError` |
| 16 | 15 | 11 | `*+ B- C- D- E- F+ G- I+ *+ B- C- D+` | `ValueError` |
| 17 | 16 | 12 | `*+ B- C- D- E- F+ G- I+ *+ B- C- D- E+` | `ValueError` |
| 18 | 17 | 13 | `*+ B- C- D- E- F+ G- I+ *+ B- C- D- E- F+ G+ *-` | `[('A', 'up', 1)]` |
| 19 | 18 | 15 | `*+ B- C- D- E- F+ G- I+ *+ B- C- D- E- F+ G- I+ *-` | `[('A', 'up', 1), ('A', 'up', 2)]` |
| 20 | 19 | 16 | `*+ B- C- D- E- F+ G- I+ *+ B- C- D- E- F+ G- I- *-` | `[('A', 'up', 1)]` |
| 21 | 18 | 14 | `*+ B- C- D- E- F+ G- I+ *+ B- C- D- E- F- H+ *-` | `[('A', 'up', 1)]` |
| 22 | 21 | 15 | `*+ B- C- D- E- F+ G- I+ *+ B- C- D- E- F- H- I+ *-` | `[('A', 'up', 1), ('A', 'down', 2)]` |
| 23 | 14 | 9 | `*+ B- C- D- E- F+ G- I+ *-` | `[('A', 'up', 1)]` |
| 24 | 5 | 6 | `*+ B- C- D- E- F- H+ *+ B+` | `ValueError` |
| 25 | 24 | 9 | `*+ B- C- D- E- F- H+ *+ B- C+` | `ValueError` |
| 26 | 25 | 10 | `*+ B- C- D- E- F- H+ *+ B- C- D+` | `ValueError` |
| 27 | 26 | 11 | `*+ B- C- D- E- F- H+ *+ B- C- D- E+` | `ValueError` |
| 28 | 27 | 12 | `*+ B- C- D- E- F- H+ *+ B- C- D- E- F+ G+ *-` | `[]` |
| 29 | 28 | 14 | `*+ B- C- D- E- F- H+ *+ B- C- D- E- F+ G- I+ *-` | `[('A', 'up', 1)]` |
| 30 | 28 | 13 | `*+ B- C- D- E- F- H+ *+ B- C- D- E- F- H+ *-` | `[]` |
| 31 | 30 | 14 | `*+ B- C- D- E- F- H+ *+ B- C- D- E- F- H- I+ *-` | `[('A', 'down', 2)]` |
| 32 | 24 | 8 | `*+ B- C- D- E- F- H+ *-` | `[]` |
| 33 | 24 | 7 | `*+ B- C- D- E- F- H- I+ *+ B+` | `ValueError` |
| 34 | 33 | 10 | `*+ B- C- D- E- F- H- I+ *+ B- C+` | `ValueError` |
| 35 | 34 | 11 | `*+ B- C- D- E- F- H- I+ *+ B- C- D+` | `ValueError` |
| 36 | 35 | 12 | `*+ B- C- D- E- F- H- I+ *+ B- C- D- E+` | `ValueError` |
| 37 | 36 | 13 | `*+ B- C- D- E- F- H- I+ *+ B- C- D- E- F+ G+ *-` | `[('A', 'down', 2)]` |
| 38 | 37 | 15 | `*+ B- C- D- E- F- H- I+ *+ B- C- D- E- F+ G- I+ *-` | `[('A', 'down', 2), ('A', 'up', 1)]` |
| 39 | 37 | 14 | `*+ B- C- D- E- F- H- I+ *+ B- C- D- E- F- H+ *-` | `[('A', 'down', 2)]` |
| 40 | 39 | 15 | `*+ B- C- D- E- F- H- I+ *+ B- C- D- E- F- H- I+ *-` | `[('A', 'down', 2), ('A', 'down', 3)]` |
| 41 | 40 | 16 | `*+ B- C- D- E- F- H- I+ *+ B- C- D- E- F- H- I- *-` | `[('A', 'down', 2)]` |
| 42 | 33 | 9 | `*+ B- C- D- E- F- H- I+ *-` | `[('A', 'down', 2)]` |
| 43 | 1 | 1 | `*-` | `[]` |
