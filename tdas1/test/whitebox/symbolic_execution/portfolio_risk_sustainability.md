# Bounded symbolic paths

At most two holdings; each route records the executed conditions and loop visits. Profile validation is delegated to recommended_asset_mix.

1. `A+` — `[None, 'low']` → `ValueError`; parent None, flip -1
2. `A- *- I+` — `[[], 'low']` → `ValueError`; parent 1, flip 0
3. `A- *+ C+` — `[[None], 'low']` → `ValueError`; parent 1, flip 0
4. `A- *+ C- D+` — `[[[]], 'low']` → `ValueError`; parent 1, flip 0
5. `A- *+ C- D- E+` — `[[[1, 1]], 'low']` → `ValueError`; parent 1, flip 0
6. `A- *+ C- D- E- F+` — `[[['bad', 1]], 'low']` → `ValueError`; parent 1, flip 0
7. `A- *+ C- D- E- F- G+` — `[[['cash', -1]], 'low']` → `ValueError`; parent 1, flip 0
8. `A- *+ C- D- E- F- G- H+ *- I+` — `[[['cash', 0]], 'low']` → `ValueError`; parent 1, flip 0
9. `A- *+ C- D- E- F- G- H- *- I- J+` — `[[['cash', 1]], 'low']` → `{'level': 'low', 'score': 0, 'limit': 35, 'suitable': True, 'status': 'within_profile'}`; parent 1, flip 0
10. `A- *+ C- D- E- F- G- H- *- I- J-` — `[[['stock', 1]], 'low']` → `{'level': 'low', 'score': 200, 'limit': 35, 'suitable': False, 'status': 'above_profile'}`; parent 1, flip 0
11. `A- *+ C- D- E- F- G- H+ *+ C- D- E- F- G- H- *- I- J+` — `[[['cash', 0], ['cash', 1]], 'low']` → `{'level': 'low', 'score': 0, 'limit': 35, 'suitable': True, 'status': 'within_profile'}`; parent 1, flip 0
12. `A- *+ C- D- E- F- G- H- *+ C- D- E- F- G- H- *- I- J-` — `[[['cash', 1], ['stock', 1]], 'low']` → `{'level': 'low', 'score': 100, 'limit': 35, 'suitable': False, 'status': 'above_profile'}`; parent 1, flip 0
13. `A- *+ C- D- E- F- G- H- *+ C- D- E- F+` — `[[['cash', 1], ['bad', 1]], 'low']` → `ValueError`; parent 1, flip 0
14. `A- *+ C- D- E- F- G- H+ *+ C+` — `[[['cash', 0], None], 'low']` → `ValueError`; parent 1, flip 0
15. `A- *+ C- D- E- F- G- H+ *+ C- D+` — `[[['cash', 0], []], 'low']` → `ValueError`; parent 1, flip 0
16. `A- *+ C- D- E- F- G- H+ *+ C- D- E+` — `[[['cash', 0], [1, 1]], 'low']` → `ValueError`; parent 1, flip 0
17. `A- *+ C- D- E- F- G- H+ *+ C- D- E- F+` — `[[['cash', 0], ['bad', 1]], 'low']` → `ValueError`; parent 1, flip 0
18. `A- *+ C- D- E- F- G- H+ *+ C- D- E- F- G+` — `[[['cash', 0], ['cash', -1]], 'low']` → `ValueError`; parent 1, flip 0
19. `A- *+ C- D- E- F- G- H+ *+ C- D- E- F- G- H+ *- I+` — `[[['cash', 0], ['cash', 0]], 'low']` → `ValueError`; parent 1, flip 0
20. `A- *+ C- D- E- F- G- H+ *+ C- D- E- F- G- H- *- I- J-` — `[[['cash', 0], ['stock', 1]], 'low']` → `{'level': 'low', 'score': 200.0, 'limit': 35, 'suitable': False, 'status': 'above_profile'}`; parent 1, flip 0
21. `A- *+ C- D- E- F- G- H- *+ C+` — `[[['cash', 1], None], 'low']` → `ValueError`; parent 1, flip 0
22. `A- *+ C- D- E- F- G- H- *+ C- D+` — `[[['cash', 1], []], 'low']` → `ValueError`; parent 1, flip 0
23. `A- *+ C- D- E- F- G- H- *+ C- D- E+` — `[[['cash', 1], [1, 1]], 'low']` → `ValueError`; parent 1, flip 0
24. `A- *+ C- D- E- F- G- H- *+ C- D- E- F- G+` — `[[['cash', 1], ['cash', -1]], 'low']` → `ValueError`; parent 1, flip 0
25. `A- *+ C- D- E- F- G- H- *+ C- D- E- F- G- H+ *- I- J+` — `[[['cash', 1], ['cash', 0]], 'low']` → `{'level': 'low', 'score': 0.0, 'limit': 35, 'suitable': True, 'status': 'within_profile'}`; parent 1, flip 0
26. `A- *+ C- D- E- F- G- H- *+ C- D- E- F- G- H- *- I- J+` — `[[['cash', 1], ['cash', 1]], 'low']` → `{'level': 'low', 'score': 0.0, 'limit': 35, 'suitable': True, 'status': 'within_profile'}`; parent 1, flip 0
27. `A- *+ C- D- E- F- G- H- *+ C- D- E- F- G- H+ *- I- J-` — `[[['stock', 1], ['cash', 0]], 'low']` → `{'level': 'low', 'score': 200.0, 'limit': 35, 'suitable': False, 'status': 'above_profile'}`; parent 1, flip 0