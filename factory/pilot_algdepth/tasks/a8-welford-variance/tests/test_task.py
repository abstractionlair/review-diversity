import math

import pytest

from solution import RunningStats


def sample_variance(values):
    mean = sum(values) / len(values)
    return sum((x - mean) ** 2 for x in values) / (len(values) - 1)


def test_fresh_instance_has_zero_count_and_raises_for_stats():
    rs = RunningStats()

    assert rs.count() == 0
    with pytest.raises(ValueError):
        rs.mean()
    with pytest.raises(ValueError):
        rs.variance()


def test_single_observation_has_mean_but_no_sample_variance():
    rs = RunningStats()
    rs.update(3.25)

    assert rs.count() == 1
    assert math.isclose(rs.mean(), 3.25, rel_tol=0.0, abs_tol=0.0)
    with pytest.raises(ValueError):
        rs.variance()


def test_exactly_two_observations_sample_variance():
    rs = RunningStats()
    rs.update(2.0)
    rs.update(4.0)

    assert rs.count() == 2
    assert math.isclose(rs.mean(), 3.0, rel_tol=1e-15, abs_tol=0.0)
    assert math.isclose(rs.variance(), 2.0, rel_tol=1e-15, abs_tol=0.0)


def test_all_identical_values_have_exact_zero_variance():
    rs = RunningStats()
    for _ in range(25):
        rs.update(42.0)

    assert rs.count() == 25
    assert math.isclose(rs.mean(), 42.0, rel_tol=0.0, abs_tol=0.0)
    assert rs.variance() == 0.0


def test_negative_and_positive_values():
    values = [-5.0, -1.0, 0.0, 2.0, 7.0]
    rs = RunningStats()
    for value in values:
        rs.update(value)

    assert rs.count() == len(values)
    assert math.isclose(rs.mean(), sum(values) / len(values), rel_tol=1e-15, abs_tol=0.0)
    assert math.isclose(rs.variance(), sample_variance(values), rel_tol=1e-15, abs_tol=0.0)


def test_incremental_fractional_values():
    values = [1.5, 2.5, 3.5, 4.5]
    rs = RunningStats()

    for index, value in enumerate(values, start=1):
        rs.update(value)
        prefix = values[:index]
        assert rs.count() == index
        assert math.isclose(rs.mean(), sum(prefix) / len(prefix), rel_tol=1e-15, abs_tol=0.0)
        if index == 1:
            with pytest.raises(ValueError):
                rs.variance()
        else:
            assert math.isclose(rs.variance(), sample_variance(prefix), rel_tol=1e-15, abs_tol=0.0)


def test_large_and_tiny_magnitudes_with_balanced_mean():
    values = [1e12, -1e12, 1e-3, -1e-3]
    rs = RunningStats()
    for value in values:
        rs.update(value)

    assert rs.count() == 4
    assert math.isclose(rs.mean(), 0.0, rel_tol=0.0, abs_tol=1e-9)
    assert math.isclose(rs.variance(), sample_variance(values), rel_tol=1e-12, abs_tol=0.0)


def test_instances_keep_independent_state():
    left = RunningStats()
    right = RunningStats()

    left.update(10.0)
    left.update(14.0)
    right.update(-3.0)

    assert left.count() == 2
    assert right.count() == 1
    assert math.isclose(left.mean(), 12.0, rel_tol=1e-15, abs_tol=0.0)
    assert math.isclose(left.variance(), 8.0, rel_tol=1e-15, abs_tol=0.0)
    assert math.isclose(right.mean(), -3.0, rel_tol=1e-15, abs_tol=0.0)
    with pytest.raises(ValueError):
        right.variance()


def test_update_accepts_values_convertible_to_float():
    rs = RunningStats()
    rs.update(1)
    rs.update(2)

    assert rs.count() == 2
    assert math.isclose(rs.mean(), 1.5, rel_tol=1e-15, abs_tol=0.0)
    assert math.isclose(rs.variance(), 0.5, rel_tol=1e-15, abs_tol=0.0)


def test_update_rejects_non_numeric_without_mutating():
    rs = RunningStats()

    with pytest.raises((TypeError, ValueError)):
        rs.update(object())

    assert rs.count() == 0
    with pytest.raises(ValueError):
        rs.mean()


def test_large_offset_tiny_spread_precision():
    rs = RunningStats()
    offsets = [(i % 7) * 1e-3 for i in range(5000)]

    for offset in offsets:
        rs.update(1e8 + offset)

    expected = sample_variance(offsets)
    assert math.isclose(rs.variance(), expected, rel_tol=1e-6, abs_tol=5e-11)
