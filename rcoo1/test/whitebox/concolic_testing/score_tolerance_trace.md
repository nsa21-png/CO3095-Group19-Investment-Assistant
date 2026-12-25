# RHEMA-02: concolic testing of score_tolerance

1. Run the seed input and note each decision the program makes.
2. Take one constraint, keep those before it and negate it.
3. Solve the new path condition by hand to get a new input.
4. Run that input, check the result and repeat until the listed paths are covered.

The path numbers match `score_tolerance_tree.md` in the symbolic_execution folder.

## Seed input

| Input | Value |
|---|---|
| answers | `[2, 2, 2, 2, 2]` |

## Runs

Valid paths are explored first, then the input checks from last to first.

| Run | Constraint now made true | New input | Path | Expected result |
|---|---|---|---|---|
| 1 | none, this is the seed | `seed input` | P7 | score: 10, level: medium, consistent: True |
| 2 | `sum(answers) <= 9 and answers[:2] in ([1, 4], [4, 1])` | `answers = [1, 4, 1, 1, 1]` | P11 | score: 8, level: low, consistent: False |
| 3 | `9 < sum(answers) <= 15 and answers[:2] == [4, 1]` | `answers = [4, 1, 2, 2, 2]` | P10 | score: 11, level: medium, consistent: False |
| 4 | `9 < sum(answers) <= 15 and answers[:2] == [1, 4]` | `answers = [1, 4, 2, 2, 2]` | P9 | score: 11, level: medium, consistent: False |
| 5 | `sum(answers) > 15` | `answers = [4, 4, 4, 3, 3]` | P8 | score: 18, level: high, consistent: True |
| 6 | `sum(answers) <= 9 and answers[:2] not in ([1, 4], [4, 1])` | `answers = [1, 2, 2, 2, 2]` | P6 | score: 9, level: low, consistent: True |
| 7 | `any(x > 4 for x in answers)` | `answers = [2, 2, 2, 2, 5]` | P5 | ValueError |
| 8 | `any(x < 1 for x in answers)` | `answers = [0, 2, 2, 2, 2]` | P4 | ValueError |
| 9 | `any(type(x) is not int for x in answers)` | `answers = [2, 2.5, 2, 2, 2]` | P3 | ValueError |
| 10 | `len(answers) != 5` | `answers = [2, 2, 2, 2]` | P2 | ValueError |
| 11 | `not isinstance(answers, (list, tuple))` | `answers = "22222"` | P1 | ValueError |

## One negation in full

Run 10 aims for P2. The seed run made `len(answers) != 5` false. Negating that constraint while keeping the ones before it gives a new path condition. The input `answers = [2, 2, 2, 2]` satisfies it, so the function should raise ValueError.
