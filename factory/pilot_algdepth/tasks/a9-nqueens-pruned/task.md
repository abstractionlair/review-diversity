# Task: Count N-Queens Solutions

Implement one function in `solution.py`:

```python
def count_n_queens_solutions(n: int) -> int:
    ...
```

Return the number of distinct ways to place `n` queens on an `n x n` chessboard so that no two queens attack each other. Queens attack along rows, columns, and both diagonal directions.

## Required behavior

- Each solution places exactly one queen in each row.
- Two solutions are distinct if any row has its queen in a different column.
- `n = 0` must return `1`: the empty placement is considered one valid solution.
- Known values exercised by the tests:

| `n` | return value |
| --- | ------------ |
| 0 | 1 |
| 1 | 1 |
| 2 | 0 |
| 3 | 0 |
| 4 | 2 |
| 5 | 10 |
| 6 | 4 |
| 7 | 40 |
| 8 | 92 |
| 9 | 352 |

## Invalid input

- If `n` is not an `int`, raise `TypeError`.
- `bool` values are not accepted even though `bool` is a subclass of `int`; raise `TypeError` for `True` or `False`.
- If `n` is a negative integer, raise `ValueError`.

## Algorithmic requirement

Use row-by-row backtracking with immediate pruning:

- Place queens one row at a time.
- Maintain running conflict state for occupied columns and both diagonal families.
- Each candidate square must be checked against that running state in `O(1)` average time.
- Do not generate all complete column permutations and then validate them afterward.
- Do not re-scan the whole partial board to check whether each new queen is safe.

The intended complexity is exponential, but in the pruned-search sense: `O(V_n)` candidate checks where `V_n` is the number of partial placements visited by the incrementally pruned row-by-row search, with `O(1)` average work per candidate check and `O(n)` auxiliary state. A full-permutation validator doing `O(n! * n^2)` pairwise checks is not acceptable.

## Performance requirement

The test suite calls:

```python
count_n_queens_solutions(9)
```

and requires both:

- the result is exactly `352`
- the call completes in less than `1.0` second

A correctly pruned backtracking implementation should finish this input comfortably within the limit on ordinary hardware.
