# Watchlist extended symbolic tree

The [report tree](watchlist_report.md) uses at most one iteration and has 20 paths. The full set below also covers a second iteration.

Enumerate view, clear, add, remove and invalid actions. For code
arguments consider absent, blank, known and unknown codes. Each saved
entry may be non-text, blank, equal to the target or different.
Two different known codes and a missing code realise equality,
inequality and duplication. Clear bypasses the loop.

The bound is zero, one or two iterations. This covers every feasible
decision sequence within that bound for well-shaped records and rules.
Malformed containers, missing keys and external exceptions are outside
the model. Longer lists have unboundedly many paths. After a successful
iteration, repeat from * with the updated accumulator. A failed guard
ends the path.

## Predicate key

- `A` means `action not in ('view', 'add', 'remove', 'clear')`
- `B` means `not isinstance(saved, (list, tuple))`
- `C` means `action in ('view', 'clear')`
- `D` means `code is not None`
- `E` means `not isinstance(code, str)`
- `F` means `not code.strip()`
- `G` means `action == 'clear'`
- `*` means `loop has another item`
- `I` means `not isinstance(item, str)`
- `J` means `not item.strip()`
- `K` means `action == 'remove'`
- `L` means `item == code`
- `M` means `item not in result`
- `N` means `action == 'add'`
- `O` means `code not in catalogue`
- `P` means `code not in result`

## Recursive decision tree for arbitrary length

A true raises ValueError. Otherwise B true raises TypeError.
When C holds, D true raises ValueError. When C is false, E or F true
raises ValueError. G true returns an empty list. Otherwise start with [].

* While there is a saved item, I or J true raises ValueError.
* K and L true skip. K false skips L. Otherwise append iff M holds.
* Re-enter the loop with the resulting list, preserving first-seen order.
* At exhaustion N false returns the result. N true with O true raises
  ValueError. Otherwise append iff P holds and return.

A repeated item can only be duplicated after a prior insertion. A
removed item cannot also be in the result. Action and target are fixed.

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
| 1 | – | – | `A+` | `ValueError` |
| 2 | 1 | 1 | `A- B+` | `TypeError` |
| 3 | 2 | 2 | `A- B- C+ D+` | `ValueError` |
| 4 | 3 | 4 | `A- B- C+ D- G+` | `[]` |
| 5 | 4 | 5 | `A- B- C+ D- G- *+ I+` | `ValueError` |
| 6 | 5 | 7 | `A- B- C+ D- G- *+ I- J+` | `ValueError` |
| 7 | 6 | 8 | `A- B- C+ D- G- *+ I- J- K- M+ *+ I+` | `ValueError` |
| 8 | 7 | 12 | `A- B- C+ D- G- *+ I- J- K- M+ *+ I- J+` | `ValueError` |
| 9 | 8 | 13 | `A- B- C+ D- G- *+ I- J- K- M+ *+ I- J- K- M+ *- N-` | `['A', 'B']` |
| 10 | 9 | 15 | `A- B- C+ D- G- *+ I- J- K- M+ *+ I- J- K- M- *- N-` | `['A']` |
| 11 | 7 | 11 | `A- B- C+ D- G- *+ I- J- K- M+ *- N-` | `['A']` |
| 12 | 5 | 6 | `A- B- C+ D- G- *- N-` | `[]` |
| 13 | 3 | 3 | `A- B- C- E+` | `ValueError` |
| 14 | 13 | 4 | `A- B- C- E- F+` | `ValueError` |
| 15 | 14 | 5 | `A- B- C- E- F- G- *+ I+` | `ValueError` |
| 16 | 15 | 8 | `A- B- C- E- F- G- *+ I- J+` | `ValueError` |
| 17 | 16 | 9 | `A- B- C- E- F- G- *+ I- J- K+ L+ *+ I+` | `ValueError` |
| 18 | 17 | 13 | `A- B- C- E- F- G- *+ I- J- K+ L+ *+ I- J+` | `ValueError` |
| 19 | 18 | 14 | `A- B- C- E- F- G- *+ I- J- K+ L+ *+ I- J- K+ L+ *- N-` | `[]` |
| 20 | 19 | 16 | `A- B- C- E- F- G- *+ I- J- K+ L+ *+ I- J- K+ L- M+ *- N-` | `['B']` |
| 21 | 17 | 12 | `A- B- C- E- F- G- *+ I- J- K+ L+ *- N-` | `[]` |
| 22 | 17 | 11 | `A- B- C- E- F- G- *+ I- J- K+ L- M+ *+ I+` | `ValueError` |
| 23 | 22 | 14 | `A- B- C- E- F- G- *+ I- J- K+ L- M+ *+ I- J+` | `ValueError` |
| 24 | 23 | 15 | `A- B- C- E- F- G- *+ I- J- K+ L- M+ *+ I- J- K+ L+ *- N-` | `['A']` |
| 25 | 24 | 17 | `A- B- C- E- F- G- *+ I- J- K+ L- M+ *+ I- J- K+ L- M+ *- N-` | `['A', 'B']` |
| 26 | 25 | 18 | `A- B- C- E- F- G- *+ I- J- K+ L- M+ *+ I- J- K+ L- M- *- N-` | `['A']` |
| 27 | 22 | 13 | `A- B- C- E- F- G- *+ I- J- K+ L- M+ *- N-` | `['A']` |
| 28 | 17 | 10 | `A- B- C- E- F- G- *+ I- J- K- M+ *+ I+` | `ValueError` |
| 29 | 28 | 13 | `A- B- C- E- F- G- *+ I- J- K- M+ *+ I- J+` | `ValueError` |
| 30 | 29 | 14 | `A- B- C- E- F- G- *+ I- J- K- M+ *+ I- J- K- M+ *- N+ O+` | `ValueError` |
| 31 | 30 | 19 | `A- B- C- E- F- G- *+ I- J- K- M+ *+ I- J- K- M+ *- N+ O- P+` | `['B', 'Z', 'A']` |
| 32 | 31 | 20 | `A- B- C- E- F- G- *+ I- J- K- M+ *+ I- J- K- M+ *- N+ O- P-` | `['A', 'B']` |
| 33 | 30 | 16 | `A- B- C- E- F- G- *+ I- J- K- M+ *+ I- J- K- M- *- N+ O+` | `ValueError` |
| 34 | 33 | 19 | `A- B- C- E- F- G- *+ I- J- K- M+ *+ I- J- K- M- *- N+ O- P+` | `['B', 'A']` |
| 35 | 34 | 20 | `A- B- C- E- F- G- *+ I- J- K- M+ *+ I- J- K- M- *- N+ O- P-` | `['A']` |
| 36 | 28 | 12 | `A- B- C- E- F- G- *+ I- J- K- M+ *- N+ O+` | `ValueError` |
| 37 | 36 | 14 | `A- B- C- E- F- G- *+ I- J- K- M+ *- N+ O- P+` | `['B', 'A']` |
| 38 | 37 | 15 | `A- B- C- E- F- G- *+ I- J- K- M+ *- N+ O- P-` | `['A']` |
| 39 | 15 | 7 | `A- B- C- E- F- G- *- N+ O+` | `ValueError` |
| 40 | 39 | 9 | `A- B- C- E- F- G- *- N+ O- P+` | `['A']` |
| 41 | 39 | 8 | `A- B- C- E- F- G- *- N-` | `[]` |
