# Task: Numerically stable streaming sample variance

Implement a small class `RunningStats` in `solution.py`.

## Public API

```python
class RunningStats:
    def __init__(self):
        ...

    def update(self, x: float) -> None:
        ...

    def count(self) -> int:
        ...

    def mean(self) -> float:
        ...

    def variance(self) -> float:
        ...
```

## Behavior

`RunningStats` maintains statistics for a stream of numeric observations.

- `__init__(self)` starts with zero observations.
- `update(self, x: float) -> None` adds one observation and returns `None`.
  - The implementation may convert `x` using normal Python `float(x)` semantics.
  - No special handling of `nan` or infinity is required.
- `count(self) -> int` returns the number of observations seen so far.
- `mean(self) -> float` returns the arithmetic mean of all observations.
  - If there are zero observations, raise `ValueError`.
- `variance(self) -> float` returns the **sample variance**, not population variance:
  - divide by `n - 1`, where `n` is the observation count.
  - If there are zero observations, raise `ValueError`.
  - If there is exactly one observation, raise `ValueError`, because sample variance is undefined for `n = 1`.

## Required algorithmic approach

Use Welford's online algorithm: maintain a running count, running mean, and `M2` accumulator for the sum of squared deviations from the current mean.

Do **not** compute variance using the algebraically equivalent but numerically unstable formula

```python
(sum_x2 - sum_x**2 / n) / (n - 1)
```

That formula suffers catastrophic cancellation when values have a very large common offset but tiny spread.

The implementation should use only the Python standard library.

## Edge cases and examples covered by tests

The tests exercise the following behavior:

1. A new instance has count `0`.
2. Calling `mean()` with no observations raises `ValueError`.
3. Calling `variance()` with no observations raises `ValueError`.
4. After one update, `count()` is `1`, `mean()` returns that value, and `variance()` raises `ValueError`.
5. `update()` returns `None`.
6. The smallest valid variance case, exactly two observations:
   - observations `[1.0, 3.0]`
   - sample variance is `2.0`.
7. All-identical observations:
   - twenty observations of `7.25`
   - mean is `7.25`
   - variance must be exactly `0.0`.
8. Mixed negative and positive values:
   - observations `[-5.0, -1.0, 0.0, 2.0, 9.0]`
   - checked against the ordinary sample-variance definition.
9. A mixture of very large and very small magnitudes:
   - observations `[1e12, 1.0, -1e12, -1.0, 3.5, -3.5]`
   - checked against the ordinary sample-variance definition.
10. Incremental prefixes:
    - after each update in `[10.0, -2.0, 4.0, 4.0]`, `count()` and `mean()` are checked;
    - once at least two values have been seen, `variance()` is checked.
11. Reversed input order:
    - the final mean and variance for a short sequence and its reverse must agree within normal floating-point tolerance.
12. Numerical-precision requirement:
    - feed 5000 observations of the form `1e8 + (i % 7) * 1e-3` for `i in range(5000)`;
    - compute the expected sample variance from the small offsets `(i % 7) * 1e-3`, not from the shifted values;
    - `variance()` must be close to that expected value using `math.isclose` with `rel_tol=1e-6` and a small absolute tolerance to account for binary representation of the shifted decimal inputs.

There is no wall-clock performance test for this task. The enforceable constraint is numerical precision.
