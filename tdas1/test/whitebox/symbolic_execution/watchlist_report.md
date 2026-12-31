# Watchlist decision tree for the report

The saved list contains at most one item. The 20 feasible paths include early errors, clear and empty inputs. Ten paths enter the loop once and ten bypass it or leave it empty. The catalogue contains A and B. Z is unknown.

Each path lists the conditions in evaluation order. A plus means true and a minus means false. An asterisk tests whether another item is available. The run number links to the full [predicate key and two-iteration tree](watchlist.md) and [test inputs](watchlist.json). The wider suite retains all 41 paths.

| Path | Run | Saved | Action | Code | Outcome | Decisions |
| --- | --- | --- | --- | --- | --- | --- |
| `P01` | `1` | `[]` | `edit` | `None` | `ValueError` | `A+` |
| `P02` | `2` | `1` | `view` | `None` | `TypeError` | `A- B+` |
| `P03` | `3` | `[]` | `view` | `' '` | `ValueError` | `A- B- C+ D+` |
| `P04` | `4` | `[]` | `clear` | `None` | `[]` | `A- B- C+ D- G+` |
| `P05` | `5` | `[None]` | `view` | `None` | `ValueError` | `A- B- C+ D- G- *+ I+` |
| `P06` | `6` | `[' ']` | `view` | `None` | `ValueError` | `A- B- C+ D- G- *+ I- J+` |
| `P07` | `11` | `['A']` | `view` | `None` | `['A']` | `A- B- C+ D- G- *+ I- J- K- M+ *- N-` |
| `P08` | `12` | `[]` | `view` | `None` | `[]` | `A- B- C+ D- G- *- N-` |
| `P09` | `13` | `[]` | `add` | `None` | `ValueError` | `A- B- C- E+` |
| `P10` | `14` | `[]` | `add` | `' '` | `ValueError` | `A- B- C- E- F+` |
| `P11` | `15` | `[None]` | `add` | `'A'` | `ValueError` | `A- B- C- E- F- G- *+ I+` |
| `P12` | `16` | `[' ']` | `add` | `'A'` | `ValueError` | `A- B- C- E- F- G- *+ I- J+` |
| `P13` | `21` | `['A']` | `remove` | `'A'` | `[]` | `A- B- C- E- F- G- *+ I- J- K+ L+ *- N-` |
| `P14` | `27` | `['A']` | `remove` | `'Z'` | `['A']` | `A- B- C- E- F- G- *+ I- J- K+ L- M+ *- N-` |
| `P15` | `36` | `['A']` | `add` | `'Z'` | `ValueError` | `A- B- C- E- F- G- *+ I- J- K- M+ *- N+ O+` |
| `P16` | `37` | `['B']` | `add` | `'A'` | `['B', 'A']` | `A- B- C- E- F- G- *+ I- J- K- M+ *- N+ O- P+` |
| `P17` | `38` | `['A']` | `add` | `'A'` | `['A']` | `A- B- C- E- F- G- *+ I- J- K- M+ *- N+ O- P-` |
| `P18` | `39` | `[]` | `add` | `'Z'` | `ValueError` | `A- B- C- E- F- G- *- N+ O+` |
| `P19` | `40` | `[]` | `add` | `'A'` | `['A']` | `A- B- C- E- F- G- *- N+ O- P+` |
| `P20` | `41` | `[]` | `remove` | `'A'` | `[]` | `A- B- C- E- F- G- *- N-` |
