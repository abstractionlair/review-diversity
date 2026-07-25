import math

import pytest

from solution import RunningStats


def sample_variance(values):
    mean = math.fsum(values) / len(values)
    return math.fsum((x - mean) ** 2 for x in values) / (len(values) - 1)


def test_empty_stats_count_and_errors():
    rs = RunningStats()

    assert rs.count() == 0
    with pytest.raises(ValueError):
        rs.mean()
    with pytest.raises(ValueError):
        rs.variance()


def test_single_observation_has_mean_but_no_sample_variance():
    rs = RunningStats()

    assert rs.update(42.5) is None

    assert rs.count() == 1
    assert math.isclose(rs.mean(), 42.5, rel_tol=0.0, abs_tol=0.0)
    with pytest.raises(ValueError):
        rs.variance()


def test_exactly_two_observations_smallest_valid_variance():
    rs = RunningStats()
    rs.update(1.0)
    rs.update(3.0)

    assert rs.count() == 2
    assert math.isclose(rs.mean(), 2.0, rel_tol=1e-15, abs_tol=0.0)
    assert math.isclose(rs.variance(), 2.0, rel_tol=1e-15, abs_tol=0.0)


def test_all_identical_values_have_exact_zero_variance():
    rs = RunningStats()

    for _ in range(20):
        rs.update(7.25)

    assert rs.count() == 20
    assert math.isclose(rs.mean(), 7.25, rel_tol=0.0, abs_tol=0.0)
    assert rs.variance() == 0.0


def test_negative_and_positive_values():
    values = [-5.0, -1.0, 0.0, 2.0, 9.0]
    rs = RunningStats()

    for value in values:
        rs.update(value)

    assert rs.count() == len(values)
    assert math.isclose(rs.mean(), math.fsum(values) / len(values), rel_tol=1e-15, abs_tol=1e-15)
    assert math.isclose(rs.variance(), sample_variance(values), rel_tol=1e-15, abs_tol=1e-15)


def test_large_and_small_magnitudes_together():
    values = [1e12, 1.0, -1e12, -1.0, 3.5, -3.5]
    rs = RunningStats()

    for value in values:
        rs.update(value)

    assert rs.count() == len(values)
    assert math.isclose(rs.mean(), math.fsum(values) / len(values), rel_tol=1e-15, abs_tol=1e-12)
    assert math.isclose(rs.variance(), sample_variance(values), rel_tol=1e-12, abs_tol=0.0)


def test_incremental_prefix_results():
    values = [10.0, -2.0, 4.0, 4.0]
    rs = RunningStats()
    seen = []

    for value in values:
        seen.append(value)
        rs.update(value)

        assert rs.count() == len(seen)
        assert math.isclose(rs.mean(), math.fsum(seen) / len(seen), rel_tol=1e-15, abs_tol=1e-15)

        if len(seen) == 1:
            with pytest.raises(ValueError):
                rs.variance()
        else:
            assert math.isclose(rs.variance(), sample_variance(seen), rel_tol=1e-15, abs_tol=1e-15)


def test_final_results_are_stable_under_reversed_order_for_short_sequence():
    values = [100.0, -50.5, 3.25, 8.125, -9.75, 1000.0]

    forward = RunningStats()
    for value in values:
        forward.update(value)

    backward = RunningStats()
    for value in reversed(values):
        backward.update(value)

    assert forward.count() == backward.count() == len(values)
    assert math.isclose(forward.mean(), backward.mean(), rel_tol=1e-14, abs_tol=1e-14)
    assert math.isclose(forward.variance(), backward.variance(), rel_tol=1e-14, abs_tol=1e-10)


def test_integer_inputs_are_accumulated_as_numeric_values():
    values = [2, 4, 4, 4, 5, 5, 7, 9]
    rs = RunningStats()

    for value in values:
        rs.update(value)

    assert rs.count() == len(values)
    assert math.isclose(rs.mean(), 5.0, rel_tol=0.0, abs_tol=0.0)
    assert math.isclose(rs.variance(), sample_variance([float(v) for v in values]), rel_tol=1e-15, abs_tol=1e-15)


def test_precision_with_large_common_offset_and_tiny_spread():
    rs = RunningStats()
    n = 5000

    for i in range(n):
        rs.update(1e8 + (i % 7) * 1e-3)

    offsets = [(i % 7) * 1e-3 for i in range(n)]
    expected = sample_variance(offsets)

    assert math.isclose(rs.variance(), expected, rel_tol=1e-6, abs_tol=2e-11)
