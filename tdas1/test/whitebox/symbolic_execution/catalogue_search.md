# catalogue_search • symbolic path tree

Fix the query to x. Each row is independently a code hit, name-only
hit or miss, with matching or mismatching type and an invalid, below,
inside or above price. The lower bound is 1. The upper bound is absent
or 2. The type is absent or fund. These partitions preserve every
evaluated predicate, including short circuits. Invalid inputs exit at
the first failing guard. Code hits skip the name test.

The bound is zero, one or two iterations. This covers every feasible
decision sequence within that bound for well-shaped records and rules.
Malformed containers, missing keys and external exceptions are outside
the model. Longer lists have unboundedly many paths. After a successful
iteration, repeat from * with the updated accumulator. A failed guard
ends the path. The price helper is analysed separately where used.

## Predicate key

- `A` means `not isinstance(query, str)`
- `B` means `kind not in (None, 'fund', 'share', 'bond')`
- `C` means `low is None`
- `D` means `maximum is not None`
- `E` means `high is None`
- `F` means `high < low`
- `*` means `loop has another item`
- `H` means `kind is not None`
- `I` means `product['kind'] != kind`
- `J` means `text not in code.casefold()`
- `K` means `text not in name`
- `L` means `price is None`
- `M` means `price < low`
- `N` means `high is not None`
- `O` means `price > high`

## Recursive decision tree for arbitrary length

A true raises TypeError. Otherwise B or C true raises ValueError.
D false skips E and F. With D true, E or F true raises ValueError.
All other initial paths reach the empty result and loop guard.

* Exhausted returns matches. Otherwise inspect the current (code, record).
* H and I true skip this record. H false bypasses I.
* J and K true skip. J false bypasses K.
* L true raises ValueError. M true skips.
* N and O true skip. N false bypasses O.
* Otherwise insert a shallow copy keyed by code and repeat.

Every skip returns to the loop guard with the same accumulator. The type
and upper-bound flags are fixed across all iterations. Each further
record independently selects a feasible item path, using a fresh code.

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
| 1 | – | – | `A+` | `TypeError` |
| 2 | 1 | 1 | `A- B+` | `ValueError` |
| 3 | 2 | 2 | `A- B- C+` | `ValueError` |
| 4 | 3 | 3 | `A- B- C- D+ E+` | `ValueError` |
| 5 | 4 | 5 | `A- B- C- D+ E- F+` | `ValueError` |
| 6 | 5 | 6 | `A- B- C- D+ E- F- *+ H+ I+ *+ H+ I+ *-` | `[]` |
| 7 | 6 | 12 | `A- B- C- D+ E- F- *+ H+ I+ *+ H+ I- J+ K+ *-` | `[]` |
| 8 | 7 | 14 | `A- B- C- D+ E- F- *+ H+ I+ *+ H+ I- J+ K- L+` | `ValueError` |
| 9 | 8 | 15 | `A- B- C- D+ E- F- *+ H+ I+ *+ H+ I- J+ K- L- M+ *-` | `[]` |
| 10 | 9 | 16 | `A- B- C- D+ E- F- *+ H+ I+ *+ H+ I- J+ K- L- M- N+ O+ *-` | `[]` |
| 11 | 10 | 18 | `A- B- C- D+ E- F- *+ H+ I+ *+ H+ I- J+ K- L- M- N+ O- *-` | `['Y1']` |
| 12 | 7 | 13 | `A- B- C- D+ E- F- *+ H+ I+ *+ H+ I- J- L+` | `ValueError` |
| 13 | 12 | 14 | `A- B- C- D+ E- F- *+ H+ I+ *+ H+ I- J- L- M+ *-` | `[]` |
| 14 | 13 | 15 | `A- B- C- D+ E- F- *+ H+ I+ *+ H+ I- J- L- M- N+ O+ *-` | `[]` |
| 15 | 14 | 17 | `A- B- C- D+ E- F- *+ H+ I+ *+ H+ I- J- L- M- N+ O- *-` | `['X1']` |
| 16 | 6 | 10 | `A- B- C- D+ E- F- *+ H+ I+ *-` | `[]` |
| 17 | 6 | 9 | `A- B- C- D+ E- F- *+ H+ I- J+ K+ *+ H+ I+ *-` | `[]` |
| 18 | 17 | 14 | `A- B- C- D+ E- F- *+ H+ I- J+ K+ *+ H+ I- J+ K+ *-` | `[]` |
| 19 | 18 | 16 | `A- B- C- D+ E- F- *+ H+ I- J+ K+ *+ H+ I- J+ K- L+` | `ValueError` |
| 20 | 19 | 17 | `A- B- C- D+ E- F- *+ H+ I- J+ K+ *+ H+ I- J+ K- L- M+ *-` | `[]` |
| 21 | 20 | 18 | `A- B- C- D+ E- F- *+ H+ I- J+ K+ *+ H+ I- J+ K- L- M- N+ O+ *-` | `[]` |
| 22 | 21 | 20 | `A- B- C- D+ E- F- *+ H+ I- J+ K+ *+ H+ I- J+ K- L- M- N+ O- *-` | `['Y1']` |
| 23 | 18 | 15 | `A- B- C- D+ E- F- *+ H+ I- J+ K+ *+ H+ I- J- L+` | `ValueError` |
| 24 | 23 | 16 | `A- B- C- D+ E- F- *+ H+ I- J+ K+ *+ H+ I- J- L- M+ *-` | `[]` |
| 25 | 24 | 17 | `A- B- C- D+ E- F- *+ H+ I- J+ K+ *+ H+ I- J- L- M- N+ O+ *-` | `[]` |
| 26 | 25 | 19 | `A- B- C- D+ E- F- *+ H+ I- J+ K+ *+ H+ I- J- L- M- N+ O- *-` | `['X1']` |
| 27 | 17 | 12 | `A- B- C- D+ E- F- *+ H+ I- J+ K+ *-` | `[]` |
| 28 | 17 | 11 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L+` | `ValueError` |
| 29 | 28 | 12 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M+ *+ H+ I+ *-` | `[]` |
| 30 | 29 | 16 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M+ *+ H+ I- J+ K+ *-` | `[]` |
| 31 | 30 | 18 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M+ *+ H+ I- J+ K- L+` | `ValueError` |
| 32 | 31 | 19 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M+ *+ H+ I- J+ K- L- M+ *-` | `[]` |
| 33 | 32 | 20 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M+ *+ H+ I- J+ K- L- M- N+ O+ *-` | `[]` |
| 34 | 33 | 22 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M+ *+ H+ I- J+ K- L- M- N+ O- *-` | `['Y1']` |
| 35 | 30 | 17 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M+ *+ H+ I- J- L+` | `ValueError` |
| 36 | 35 | 18 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M+ *+ H+ I- J- L- M+ *-` | `[]` |
| 37 | 36 | 19 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M+ *+ H+ I- J- L- M- N+ O+ *-` | `[]` |
| 38 | 37 | 21 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M+ *+ H+ I- J- L- M- N+ O- *-` | `['X1']` |
| 39 | 29 | 14 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M+ *-` | `[]` |
| 40 | 29 | 13 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O+ *+ H+ I+ *-` | `[]` |
| 41 | 40 | 18 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O+ *+ H+ I- J+ K+ *-` | `[]` |
| 42 | 41 | 20 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O+ *+ H+ I- J+ K- L+` | `ValueError` |
| 43 | 42 | 21 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O+ *+ H+ I- J+ K- L- M+ *-` | `[]` |
| 44 | 43 | 22 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O+ *+ H+ I- J+ K- L- M- N+ O+ *-` | `[]` |
| 45 | 44 | 24 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O+ *+ H+ I- J+ K- L- M- N+ O- *-` | `['Y1']` |
| 46 | 41 | 19 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O+ *+ H+ I- J- L+` | `ValueError` |
| 47 | 46 | 20 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O+ *+ H+ I- J- L- M+ *-` | `[]` |
| 48 | 47 | 21 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O+ *+ H+ I- J- L- M- N+ O+ *-` | `[]` |
| 49 | 48 | 23 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O+ *+ H+ I- J- L- M- N+ O- *-` | `['X1']` |
| 50 | 40 | 16 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O+ *-` | `[]` |
| 51 | 40 | 15 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O- *+ H+ I+ *-` | `['Y0']` |
| 52 | 51 | 18 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O- *+ H+ I- J+ K+ *-` | `['Y0']` |
| 53 | 52 | 20 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O- *+ H+ I- J+ K- L+` | `ValueError` |
| 54 | 53 | 21 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O- *+ H+ I- J+ K- L- M+ *-` | `['Y0']` |
| 55 | 54 | 22 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O- *+ H+ I- J+ K- L- M- N+ O+ *-` | `['Y0']` |
| 56 | 55 | 24 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O- *+ H+ I- J+ K- L- M- N+ O- *-` | `['Y0', 'Y1']` |
| 57 | 52 | 19 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O- *+ H+ I- J- L+` | `ValueError` |
| 58 | 57 | 20 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O- *+ H+ I- J- L- M+ *-` | `['Y0']` |
| 59 | 58 | 21 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O- *+ H+ I- J- L- M- N+ O+ *-` | `['Y0']` |
| 60 | 59 | 23 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O- *+ H+ I- J- L- M- N+ O- *-` | `['Y0', 'X1']` |
| 61 | 51 | 16 | `A- B- C- D+ E- F- *+ H+ I- J+ K- L- M- N+ O- *-` | `['Y0']` |
| 62 | 17 | 10 | `A- B- C- D+ E- F- *+ H+ I- J- L+` | `ValueError` |
| 63 | 62 | 11 | `A- B- C- D+ E- F- *+ H+ I- J- L- M+ *+ H+ I+ *-` | `[]` |
| 64 | 63 | 15 | `A- B- C- D+ E- F- *+ H+ I- J- L- M+ *+ H+ I- J+ K+ *-` | `[]` |
| 65 | 64 | 17 | `A- B- C- D+ E- F- *+ H+ I- J- L- M+ *+ H+ I- J+ K- L+` | `ValueError` |
| 66 | 65 | 18 | `A- B- C- D+ E- F- *+ H+ I- J- L- M+ *+ H+ I- J+ K- L- M+ *-` | `[]` |
| 67 | 66 | 19 | `A- B- C- D+ E- F- *+ H+ I- J- L- M+ *+ H+ I- J+ K- L- M- N+ O+ *-` | `[]` |
| 68 | 67 | 21 | `A- B- C- D+ E- F- *+ H+ I- J- L- M+ *+ H+ I- J+ K- L- M- N+ O- *-` | `['Y1']` |
| 69 | 64 | 16 | `A- B- C- D+ E- F- *+ H+ I- J- L- M+ *+ H+ I- J- L+` | `ValueError` |
| 70 | 69 | 17 | `A- B- C- D+ E- F- *+ H+ I- J- L- M+ *+ H+ I- J- L- M+ *-` | `[]` |
| 71 | 70 | 18 | `A- B- C- D+ E- F- *+ H+ I- J- L- M+ *+ H+ I- J- L- M- N+ O+ *-` | `[]` |
| 72 | 71 | 20 | `A- B- C- D+ E- F- *+ H+ I- J- L- M+ *+ H+ I- J- L- M- N+ O- *-` | `['X1']` |
| 73 | 63 | 13 | `A- B- C- D+ E- F- *+ H+ I- J- L- M+ *-` | `[]` |
| 74 | 63 | 12 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O+ *+ H+ I+ *-` | `[]` |
| 75 | 74 | 17 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O+ *+ H+ I- J+ K+ *-` | `[]` |
| 76 | 75 | 19 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O+ *+ H+ I- J+ K- L+` | `ValueError` |
| 77 | 76 | 20 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O+ *+ H+ I- J+ K- L- M+ *-` | `[]` |
| 78 | 77 | 21 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O+ *+ H+ I- J+ K- L- M- N+ O+ *-` | `[]` |
| 79 | 78 | 23 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O+ *+ H+ I- J+ K- L- M- N+ O- *-` | `['Y1']` |
| 80 | 75 | 18 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O+ *+ H+ I- J- L+` | `ValueError` |
| 81 | 80 | 19 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O+ *+ H+ I- J- L- M+ *-` | `[]` |
| 82 | 81 | 20 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O+ *+ H+ I- J- L- M- N+ O+ *-` | `[]` |
| 83 | 82 | 22 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O+ *+ H+ I- J- L- M- N+ O- *-` | `['X1']` |
| 84 | 74 | 15 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O+ *-` | `[]` |
| 85 | 74 | 14 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O- *+ H+ I+ *-` | `['X0']` |
| 86 | 85 | 17 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O- *+ H+ I- J+ K+ *-` | `['X0']` |
| 87 | 86 | 19 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O- *+ H+ I- J+ K- L+` | `ValueError` |
| 88 | 87 | 20 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O- *+ H+ I- J+ K- L- M+ *-` | `['X0']` |
| 89 | 88 | 21 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O- *+ H+ I- J+ K- L- M- N+ O+ *-` | `['X0']` |
| 90 | 89 | 23 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O- *+ H+ I- J+ K- L- M- N+ O- *-` | `['X0', 'Y1']` |
| 91 | 86 | 18 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O- *+ H+ I- J- L+` | `ValueError` |
| 92 | 91 | 19 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O- *+ H+ I- J- L- M+ *-` | `['X0']` |
| 93 | 92 | 20 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O- *+ H+ I- J- L- M- N+ O+ *-` | `['X0']` |
| 94 | 93 | 22 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O- *+ H+ I- J- L- M- N+ O- *-` | `['X0', 'X1']` |
| 95 | 85 | 15 | `A- B- C- D+ E- F- *+ H+ I- J- L- M- N+ O- *-` | `['X0']` |
| 96 | 6 | 8 | `A- B- C- D+ E- F- *+ H- J+ K+ *+ H- J+ K+ *-` | `[]` |
| 97 | 96 | 14 | `A- B- C- D+ E- F- *+ H- J+ K+ *+ H- J+ K- L+` | `ValueError` |
| 98 | 97 | 15 | `A- B- C- D+ E- F- *+ H- J+ K+ *+ H- J+ K- L- M+ *-` | `[]` |
| 99 | 98 | 16 | `A- B- C- D+ E- F- *+ H- J+ K+ *+ H- J+ K- L- M- N+ O+ *-` | `[]` |
| 100 | 99 | 18 | `A- B- C- D+ E- F- *+ H- J+ K+ *+ H- J+ K- L- M- N+ O- *-` | `['Y1']` |
| 101 | 96 | 13 | `A- B- C- D+ E- F- *+ H- J+ K+ *+ H- J- L+` | `ValueError` |
| 102 | 101 | 14 | `A- B- C- D+ E- F- *+ H- J+ K+ *+ H- J- L- M+ *-` | `[]` |
| 103 | 102 | 15 | `A- B- C- D+ E- F- *+ H- J+ K+ *+ H- J- L- M- N+ O+ *-` | `[]` |
| 104 | 103 | 17 | `A- B- C- D+ E- F- *+ H- J+ K+ *+ H- J- L- M- N+ O- *-` | `['X1']` |
| 105 | 96 | 11 | `A- B- C- D+ E- F- *+ H- J+ K+ *-` | `[]` |
| 106 | 96 | 10 | `A- B- C- D+ E- F- *+ H- J+ K- L+` | `ValueError` |
| 107 | 106 | 11 | `A- B- C- D+ E- F- *+ H- J+ K- L- M+ *+ H- J+ K+ *-` | `[]` |
| 108 | 107 | 16 | `A- B- C- D+ E- F- *+ H- J+ K- L- M+ *+ H- J+ K- L+` | `ValueError` |
| 109 | 108 | 17 | `A- B- C- D+ E- F- *+ H- J+ K- L- M+ *+ H- J+ K- L- M+ *-` | `[]` |
| 110 | 109 | 18 | `A- B- C- D+ E- F- *+ H- J+ K- L- M+ *+ H- J+ K- L- M- N+ O+ *-` | `[]` |
| 111 | 110 | 20 | `A- B- C- D+ E- F- *+ H- J+ K- L- M+ *+ H- J+ K- L- M- N+ O- *-` | `['Y1']` |
| 112 | 107 | 15 | `A- B- C- D+ E- F- *+ H- J+ K- L- M+ *+ H- J- L+` | `ValueError` |
| 113 | 112 | 16 | `A- B- C- D+ E- F- *+ H- J+ K- L- M+ *+ H- J- L- M+ *-` | `[]` |
| 114 | 113 | 17 | `A- B- C- D+ E- F- *+ H- J+ K- L- M+ *+ H- J- L- M- N+ O+ *-` | `[]` |
| 115 | 114 | 19 | `A- B- C- D+ E- F- *+ H- J+ K- L- M+ *+ H- J- L- M- N+ O- *-` | `['X1']` |
| 116 | 107 | 13 | `A- B- C- D+ E- F- *+ H- J+ K- L- M+ *-` | `[]` |
| 117 | 107 | 12 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O+ *+ H- J+ K+ *-` | `[]` |
| 118 | 117 | 18 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O+ *+ H- J+ K- L+` | `ValueError` |
| 119 | 118 | 19 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O+ *+ H- J+ K- L- M+ *-` | `[]` |
| 120 | 119 | 20 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O+ *+ H- J+ K- L- M- N+ O+ *-` | `[]` |
| 121 | 120 | 22 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O+ *+ H- J+ K- L- M- N+ O- *-` | `['Y1']` |
| 122 | 117 | 17 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O+ *+ H- J- L+` | `ValueError` |
| 123 | 122 | 18 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O+ *+ H- J- L- M+ *-` | `[]` |
| 124 | 123 | 19 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O+ *+ H- J- L- M- N+ O+ *-` | `[]` |
| 125 | 124 | 21 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O+ *+ H- J- L- M- N+ O- *-` | `['X1']` |
| 126 | 117 | 15 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O+ *-` | `[]` |
| 127 | 117 | 14 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O- *+ H- J+ K+ *-` | `['Y0']` |
| 128 | 127 | 18 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O- *+ H- J+ K- L+` | `ValueError` |
| 129 | 128 | 19 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O- *+ H- J+ K- L- M+ *-` | `['Y0']` |
| 130 | 129 | 20 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O- *+ H- J+ K- L- M- N+ O+ *-` | `['Y0']` |
| 131 | 130 | 22 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O- *+ H- J+ K- L- M- N+ O- *-` | `['Y0', 'Y1']` |
| 132 | 127 | 17 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O- *+ H- J- L+` | `ValueError` |
| 133 | 132 | 18 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O- *+ H- J- L- M+ *-` | `['Y0']` |
| 134 | 133 | 19 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O- *+ H- J- L- M- N+ O+ *-` | `['Y0']` |
| 135 | 134 | 21 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O- *+ H- J- L- M- N+ O- *-` | `['Y0', 'X1']` |
| 136 | 127 | 15 | `A- B- C- D+ E- F- *+ H- J+ K- L- M- N+ O- *-` | `['Y0']` |
| 137 | 96 | 9 | `A- B- C- D+ E- F- *+ H- J- L+` | `ValueError` |
| 138 | 137 | 10 | `A- B- C- D+ E- F- *+ H- J- L- M+ *+ H- J+ K+ *-` | `[]` |
| 139 | 138 | 15 | `A- B- C- D+ E- F- *+ H- J- L- M+ *+ H- J+ K- L+` | `ValueError` |
| 140 | 139 | 16 | `A- B- C- D+ E- F- *+ H- J- L- M+ *+ H- J+ K- L- M+ *-` | `[]` |
| 141 | 140 | 17 | `A- B- C- D+ E- F- *+ H- J- L- M+ *+ H- J+ K- L- M- N+ O+ *-` | `[]` |
| 142 | 141 | 19 | `A- B- C- D+ E- F- *+ H- J- L- M+ *+ H- J+ K- L- M- N+ O- *-` | `['Y1']` |
| 143 | 138 | 14 | `A- B- C- D+ E- F- *+ H- J- L- M+ *+ H- J- L+` | `ValueError` |
| 144 | 143 | 15 | `A- B- C- D+ E- F- *+ H- J- L- M+ *+ H- J- L- M+ *-` | `[]` |
| 145 | 144 | 16 | `A- B- C- D+ E- F- *+ H- J- L- M+ *+ H- J- L- M- N+ O+ *-` | `[]` |
| 146 | 145 | 18 | `A- B- C- D+ E- F- *+ H- J- L- M+ *+ H- J- L- M- N+ O- *-` | `['X1']` |
| 147 | 138 | 12 | `A- B- C- D+ E- F- *+ H- J- L- M+ *-` | `[]` |
| 148 | 138 | 11 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O+ *+ H- J+ K+ *-` | `[]` |
| 149 | 148 | 17 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O+ *+ H- J+ K- L+` | `ValueError` |
| 150 | 149 | 18 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O+ *+ H- J+ K- L- M+ *-` | `[]` |
| 151 | 150 | 19 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O+ *+ H- J+ K- L- M- N+ O+ *-` | `[]` |
| 152 | 151 | 21 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O+ *+ H- J+ K- L- M- N+ O- *-` | `['Y1']` |
| 153 | 148 | 16 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O+ *+ H- J- L+` | `ValueError` |
| 154 | 153 | 17 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O+ *+ H- J- L- M+ *-` | `[]` |
| 155 | 154 | 18 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O+ *+ H- J- L- M- N+ O+ *-` | `[]` |
| 156 | 155 | 20 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O+ *+ H- J- L- M- N+ O- *-` | `['X1']` |
| 157 | 148 | 14 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O+ *-` | `[]` |
| 158 | 148 | 13 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O- *+ H- J+ K+ *-` | `['X0']` |
| 159 | 158 | 17 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O- *+ H- J+ K- L+` | `ValueError` |
| 160 | 159 | 18 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O- *+ H- J+ K- L- M+ *-` | `['X0']` |
| 161 | 160 | 19 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O- *+ H- J+ K- L- M- N+ O+ *-` | `['X0']` |
| 162 | 161 | 21 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O- *+ H- J+ K- L- M- N+ O- *-` | `['X0', 'Y1']` |
| 163 | 158 | 16 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O- *+ H- J- L+` | `ValueError` |
| 164 | 163 | 17 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O- *+ H- J- L- M+ *-` | `['X0']` |
| 165 | 164 | 18 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O- *+ H- J- L- M- N+ O+ *-` | `['X0']` |
| 166 | 165 | 20 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O- *+ H- J- L- M- N+ O- *-` | `['X0', 'X1']` |
| 167 | 158 | 14 | `A- B- C- D+ E- F- *+ H- J- L- M- N+ O- *-` | `['X0']` |
| 168 | 6 | 7 | `A- B- C- D+ E- F- *-` | `[]` |
| 169 | 4 | 4 | `A- B- C- D- *+ H+ I+ *+ H+ I+ *-` | `[]` |
| 170 | 169 | 10 | `A- B- C- D- *+ H+ I+ *+ H+ I- J+ K+ *-` | `[]` |
| 171 | 170 | 12 | `A- B- C- D- *+ H+ I+ *+ H+ I- J+ K- L+` | `ValueError` |
| 172 | 171 | 13 | `A- B- C- D- *+ H+ I+ *+ H+ I- J+ K- L- M+ *-` | `[]` |
| 173 | 172 | 14 | `A- B- C- D- *+ H+ I+ *+ H+ I- J+ K- L- M- N- *-` | `['Y1']` |
| 174 | 170 | 11 | `A- B- C- D- *+ H+ I+ *+ H+ I- J- L+` | `ValueError` |
| 175 | 174 | 12 | `A- B- C- D- *+ H+ I+ *+ H+ I- J- L- M+ *-` | `[]` |
| 176 | 175 | 13 | `A- B- C- D- *+ H+ I+ *+ H+ I- J- L- M- N- *-` | `['X1']` |
| 177 | 169 | 8 | `A- B- C- D- *+ H+ I+ *-` | `[]` |
| 178 | 169 | 7 | `A- B- C- D- *+ H+ I- J+ K+ *+ H+ I+ *-` | `[]` |
| 179 | 178 | 12 | `A- B- C- D- *+ H+ I- J+ K+ *+ H+ I- J+ K+ *-` | `[]` |
| 180 | 179 | 14 | `A- B- C- D- *+ H+ I- J+ K+ *+ H+ I- J+ K- L+` | `ValueError` |
| 181 | 180 | 15 | `A- B- C- D- *+ H+ I- J+ K+ *+ H+ I- J+ K- L- M+ *-` | `[]` |
| 182 | 181 | 16 | `A- B- C- D- *+ H+ I- J+ K+ *+ H+ I- J+ K- L- M- N- *-` | `['Y1']` |
| 183 | 179 | 13 | `A- B- C- D- *+ H+ I- J+ K+ *+ H+ I- J- L+` | `ValueError` |
| 184 | 183 | 14 | `A- B- C- D- *+ H+ I- J+ K+ *+ H+ I- J- L- M+ *-` | `[]` |
| 185 | 184 | 15 | `A- B- C- D- *+ H+ I- J+ K+ *+ H+ I- J- L- M- N- *-` | `['X1']` |
| 186 | 178 | 10 | `A- B- C- D- *+ H+ I- J+ K+ *-` | `[]` |
| 187 | 178 | 9 | `A- B- C- D- *+ H+ I- J+ K- L+` | `ValueError` |
| 188 | 187 | 10 | `A- B- C- D- *+ H+ I- J+ K- L- M+ *+ H+ I+ *-` | `[]` |
| 189 | 188 | 14 | `A- B- C- D- *+ H+ I- J+ K- L- M+ *+ H+ I- J+ K+ *-` | `[]` |
| 190 | 189 | 16 | `A- B- C- D- *+ H+ I- J+ K- L- M+ *+ H+ I- J+ K- L+` | `ValueError` |
| 191 | 190 | 17 | `A- B- C- D- *+ H+ I- J+ K- L- M+ *+ H+ I- J+ K- L- M+ *-` | `[]` |
| 192 | 191 | 18 | `A- B- C- D- *+ H+ I- J+ K- L- M+ *+ H+ I- J+ K- L- M- N- *-` | `['Y1']` |
| 193 | 189 | 15 | `A- B- C- D- *+ H+ I- J+ K- L- M+ *+ H+ I- J- L+` | `ValueError` |
| 194 | 193 | 16 | `A- B- C- D- *+ H+ I- J+ K- L- M+ *+ H+ I- J- L- M+ *-` | `[]` |
| 195 | 194 | 17 | `A- B- C- D- *+ H+ I- J+ K- L- M+ *+ H+ I- J- L- M- N- *-` | `['X1']` |
| 196 | 188 | 12 | `A- B- C- D- *+ H+ I- J+ K- L- M+ *-` | `[]` |
| 197 | 188 | 11 | `A- B- C- D- *+ H+ I- J+ K- L- M- N- *+ H+ I+ *-` | `['Y0']` |
| 198 | 197 | 15 | `A- B- C- D- *+ H+ I- J+ K- L- M- N- *+ H+ I- J+ K+ *-` | `['Y0']` |
| 199 | 198 | 17 | `A- B- C- D- *+ H+ I- J+ K- L- M- N- *+ H+ I- J+ K- L+` | `ValueError` |
| 200 | 199 | 18 | `A- B- C- D- *+ H+ I- J+ K- L- M- N- *+ H+ I- J+ K- L- M+ *-` | `['Y0']` |
| 201 | 200 | 19 | `A- B- C- D- *+ H+ I- J+ K- L- M- N- *+ H+ I- J+ K- L- M- N- *-` | `['Y0', 'Y1']` |
| 202 | 198 | 16 | `A- B- C- D- *+ H+ I- J+ K- L- M- N- *+ H+ I- J- L+` | `ValueError` |
| 203 | 202 | 17 | `A- B- C- D- *+ H+ I- J+ K- L- M- N- *+ H+ I- J- L- M+ *-` | `['Y0']` |
| 204 | 203 | 18 | `A- B- C- D- *+ H+ I- J+ K- L- M- N- *+ H+ I- J- L- M- N- *-` | `['Y0', 'X1']` |
| 205 | 197 | 13 | `A- B- C- D- *+ H+ I- J+ K- L- M- N- *-` | `['Y0']` |
| 206 | 178 | 8 | `A- B- C- D- *+ H+ I- J- L+` | `ValueError` |
| 207 | 206 | 9 | `A- B- C- D- *+ H+ I- J- L- M+ *+ H+ I+ *-` | `[]` |
| 208 | 207 | 13 | `A- B- C- D- *+ H+ I- J- L- M+ *+ H+ I- J+ K+ *-` | `[]` |
| 209 | 208 | 15 | `A- B- C- D- *+ H+ I- J- L- M+ *+ H+ I- J+ K- L+` | `ValueError` |
| 210 | 209 | 16 | `A- B- C- D- *+ H+ I- J- L- M+ *+ H+ I- J+ K- L- M+ *-` | `[]` |
| 211 | 210 | 17 | `A- B- C- D- *+ H+ I- J- L- M+ *+ H+ I- J+ K- L- M- N- *-` | `['Y1']` |
| 212 | 208 | 14 | `A- B- C- D- *+ H+ I- J- L- M+ *+ H+ I- J- L+` | `ValueError` |
| 213 | 212 | 15 | `A- B- C- D- *+ H+ I- J- L- M+ *+ H+ I- J- L- M+ *-` | `[]` |
| 214 | 213 | 16 | `A- B- C- D- *+ H+ I- J- L- M+ *+ H+ I- J- L- M- N- *-` | `['X1']` |
| 215 | 207 | 11 | `A- B- C- D- *+ H+ I- J- L- M+ *-` | `[]` |
| 216 | 207 | 10 | `A- B- C- D- *+ H+ I- J- L- M- N- *+ H+ I+ *-` | `['X0']` |
| 217 | 216 | 14 | `A- B- C- D- *+ H+ I- J- L- M- N- *+ H+ I- J+ K+ *-` | `['X0']` |
| 218 | 217 | 16 | `A- B- C- D- *+ H+ I- J- L- M- N- *+ H+ I- J+ K- L+` | `ValueError` |
| 219 | 218 | 17 | `A- B- C- D- *+ H+ I- J- L- M- N- *+ H+ I- J+ K- L- M+ *-` | `['X0']` |
| 220 | 219 | 18 | `A- B- C- D- *+ H+ I- J- L- M- N- *+ H+ I- J+ K- L- M- N- *-` | `['X0', 'Y1']` |
| 221 | 217 | 15 | `A- B- C- D- *+ H+ I- J- L- M- N- *+ H+ I- J- L+` | `ValueError` |
| 222 | 221 | 16 | `A- B- C- D- *+ H+ I- J- L- M- N- *+ H+ I- J- L- M+ *-` | `['X0']` |
| 223 | 222 | 17 | `A- B- C- D- *+ H+ I- J- L- M- N- *+ H+ I- J- L- M- N- *-` | `['X0', 'X1']` |
| 224 | 216 | 12 | `A- B- C- D- *+ H+ I- J- L- M- N- *-` | `['X0']` |
| 225 | 169 | 6 | `A- B- C- D- *+ H- J+ K+ *+ H- J+ K+ *-` | `[]` |
| 226 | 225 | 12 | `A- B- C- D- *+ H- J+ K+ *+ H- J+ K- L+` | `ValueError` |
| 227 | 226 | 13 | `A- B- C- D- *+ H- J+ K+ *+ H- J+ K- L- M+ *-` | `[]` |
| 228 | 227 | 14 | `A- B- C- D- *+ H- J+ K+ *+ H- J+ K- L- M- N- *-` | `['Y1']` |
| 229 | 225 | 11 | `A- B- C- D- *+ H- J+ K+ *+ H- J- L+` | `ValueError` |
| 230 | 229 | 12 | `A- B- C- D- *+ H- J+ K+ *+ H- J- L- M+ *-` | `[]` |
| 231 | 230 | 13 | `A- B- C- D- *+ H- J+ K+ *+ H- J- L- M- N- *-` | `['X1']` |
| 232 | 225 | 9 | `A- B- C- D- *+ H- J+ K+ *-` | `[]` |
| 233 | 225 | 8 | `A- B- C- D- *+ H- J+ K- L+` | `ValueError` |
| 234 | 233 | 9 | `A- B- C- D- *+ H- J+ K- L- M+ *+ H- J+ K+ *-` | `[]` |
| 235 | 234 | 14 | `A- B- C- D- *+ H- J+ K- L- M+ *+ H- J+ K- L+` | `ValueError` |
| 236 | 235 | 15 | `A- B- C- D- *+ H- J+ K- L- M+ *+ H- J+ K- L- M+ *-` | `[]` |
| 237 | 236 | 16 | `A- B- C- D- *+ H- J+ K- L- M+ *+ H- J+ K- L- M- N- *-` | `['Y1']` |
| 238 | 234 | 13 | `A- B- C- D- *+ H- J+ K- L- M+ *+ H- J- L+` | `ValueError` |
| 239 | 238 | 14 | `A- B- C- D- *+ H- J+ K- L- M+ *+ H- J- L- M+ *-` | `[]` |
| 240 | 239 | 15 | `A- B- C- D- *+ H- J+ K- L- M+ *+ H- J- L- M- N- *-` | `['X1']` |
| 241 | 234 | 11 | `A- B- C- D- *+ H- J+ K- L- M+ *-` | `[]` |
| 242 | 234 | 10 | `A- B- C- D- *+ H- J+ K- L- M- N- *+ H- J+ K+ *-` | `['Y0']` |
| 243 | 242 | 15 | `A- B- C- D- *+ H- J+ K- L- M- N- *+ H- J+ K- L+` | `ValueError` |
| 244 | 243 | 16 | `A- B- C- D- *+ H- J+ K- L- M- N- *+ H- J+ K- L- M+ *-` | `['Y0']` |
| 245 | 244 | 17 | `A- B- C- D- *+ H- J+ K- L- M- N- *+ H- J+ K- L- M- N- *-` | `['Y0', 'Y1']` |
| 246 | 242 | 14 | `A- B- C- D- *+ H- J+ K- L- M- N- *+ H- J- L+` | `ValueError` |
| 247 | 246 | 15 | `A- B- C- D- *+ H- J+ K- L- M- N- *+ H- J- L- M+ *-` | `['Y0']` |
| 248 | 247 | 16 | `A- B- C- D- *+ H- J+ K- L- M- N- *+ H- J- L- M- N- *-` | `['Y0', 'X1']` |
| 249 | 242 | 12 | `A- B- C- D- *+ H- J+ K- L- M- N- *-` | `['Y0']` |
| 250 | 225 | 7 | `A- B- C- D- *+ H- J- L+` | `ValueError` |
| 251 | 250 | 8 | `A- B- C- D- *+ H- J- L- M+ *+ H- J+ K+ *-` | `[]` |
| 252 | 251 | 13 | `A- B- C- D- *+ H- J- L- M+ *+ H- J+ K- L+` | `ValueError` |
| 253 | 252 | 14 | `A- B- C- D- *+ H- J- L- M+ *+ H- J+ K- L- M+ *-` | `[]` |
| 254 | 253 | 15 | `A- B- C- D- *+ H- J- L- M+ *+ H- J+ K- L- M- N- *-` | `['Y1']` |
| 255 | 251 | 12 | `A- B- C- D- *+ H- J- L- M+ *+ H- J- L+` | `ValueError` |
| 256 | 255 | 13 | `A- B- C- D- *+ H- J- L- M+ *+ H- J- L- M+ *-` | `[]` |
| 257 | 256 | 14 | `A- B- C- D- *+ H- J- L- M+ *+ H- J- L- M- N- *-` | `['X1']` |
| 258 | 251 | 10 | `A- B- C- D- *+ H- J- L- M+ *-` | `[]` |
| 259 | 251 | 9 | `A- B- C- D- *+ H- J- L- M- N- *+ H- J+ K+ *-` | `['X0']` |
| 260 | 259 | 14 | `A- B- C- D- *+ H- J- L- M- N- *+ H- J+ K- L+` | `ValueError` |
| 261 | 260 | 15 | `A- B- C- D- *+ H- J- L- M- N- *+ H- J+ K- L- M+ *-` | `['X0']` |
| 262 | 261 | 16 | `A- B- C- D- *+ H- J- L- M- N- *+ H- J+ K- L- M- N- *-` | `['X0', 'Y1']` |
| 263 | 259 | 13 | `A- B- C- D- *+ H- J- L- M- N- *+ H- J- L+` | `ValueError` |
| 264 | 263 | 14 | `A- B- C- D- *+ H- J- L- M- N- *+ H- J- L- M+ *-` | `['X0']` |
| 265 | 264 | 15 | `A- B- C- D- *+ H- J- L- M- N- *+ H- J- L- M- N- *-` | `['X0', 'X1']` |
| 266 | 259 | 11 | `A- B- C- D- *+ H- J- L- M- N- *-` | `['X0']` |
| 267 | 169 | 5 | `A- B- C- D- *-` | `[]` |
