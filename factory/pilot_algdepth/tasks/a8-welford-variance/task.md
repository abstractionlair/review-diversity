# Task: numerically stable streaming statistics

Implement a small class named `RunningStats` in `solution.py`.

## Public API

```python
class RunningStats:
    def __init__(self) -> None: ...

    def update(self, x: float) -> None: ...

    def count(self) -> int: ...

    def mean(self) -> float: ...

    def variance(self) -> float: ...
```

## Behavior

`RunningStats` stores a stream of numeric observations and reports the current count, arithmetic mean, and **sample variance**.

- `update(x)` adds one observation.
  - Convert `x` with `float(x)` before updating internal state.
  - If `float(x)` raises `TypeError` or `ValueError`, let that exception propagate and do not mutate the instance.
  - No special validation for `nan` or infinities is required.

- `count()` returns the number of successfully added observations as an `int`.

- `mean()` returns the arithmetic mean of all observations as a `float`.
  - If there are zero observations, raise `ValueError`.

- `variance()` returns the **sample variance** as a `float`, dividing by `n - 1`, not by `n`.
  - If there are zero observations, raise `ValueError`.
  - If there is exactly one observation, raise `ValueError`, because sample variance is undefined for `n = 1`.

## Required numerical approach

Use Welford's online algorithm: maintain the running count, mean, and M2 accumulator. Each `update` must run in `O(1)` time and use `O(1)` additional memory.

Do **not** compute variance from the algebraically equivalent but numerically unstable formula

```python
(sum_x2 - sum_x ** 2 / n) / (n - 1)
```

That formula suffers catastrophic cancellation when observations have a large common offset and tiny true spread.

## Edge cases covered by the tests

The tests exercise all of the following:

- A fresh instance has count `0`.
- Calling `mean()` with zero observations raises `ValueError`.
- Calling `variance()` with zero observations raises `ValueError`.
- After exactly one observation:
  - `count()` is `1`;
  - `mean()` returns that value;
  - `variance()` raises `ValueError`.
- Exactly two observations, the smallest valid case for sample variance.
- All-identical observations must produce variance exactly `0.0`.
- Negative and positive values mixed together.
- Fractional values with checks after incremental updates.
- A mixture of very large and very small magnitudes.
- Multiple `RunningStats` instances must keep independent state.
- Numeric inputs such as integers must be accepted via `float(x)`.
- Non-numeric input that cannot be converted with `float(x)` raises `TypeError` or `ValueError` and leaves the instance unchanged.
- A numerical-precision stress case with 5000 values:
  - values are `1e8 + (i % 7) * 1e-3` for `i in range(5000)`;
  - the expected sample variance is computed from the small offsets `(i % 7) * 1e-3`;
  - `variance()` must be close to that expected value with `rel_tol=1e-6` and `abs_tol=5e-11`.

There is no wall-clock performance test for this task; the enforceable constraint is numerical precision.
