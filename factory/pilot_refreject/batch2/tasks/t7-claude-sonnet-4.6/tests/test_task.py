import pytest
from solution import sliding_window_median


# ---------- error / edge-case tests ----------

def test_empty_list_raises():
    with pytest.raises(ValueError, match="nums must not be empty"):
        sliding_window_median([], 1)


def test_k_less_than_1_raises():
    with pytest.raises(ValueError, match="k must be at least 1"):
        sliding_window_median([1, 2, 3], 0)


def test_k_negative_raises():
    with pytest.raises(ValueError, match="k must be at least 1"):
        sliding_window_median([1, 2, 3], -5)


def test_k_greater_than_length_raises():
    with pytest.raises(ValueError, match="k must not exceed the length of nums"):
        sliding_window_median([1, 2, 3], 5)


def test_error_order_empty_before_k_less_than_1():
    """Empty list check should fire before k < 1 check."""
    with pytest.raises(ValueError, match="nums must not be empty"):
        sliding_window_median([], 0)


def test_error_order_empty_before_k_too_large():
    """Empty list check should fire before k > len check."""
    with pytest.raises(ValueError, match="nums must not be empty"):
        sliding_window_median([], 5)


# ---------- basic correctness tests ----------

def test_k_equals_1_returns_copy_as_original_values():
    nums = [4, 1, 7, 2]
    result = sliding_window_median(nums, 1)
    assert result == [4, 1, 7, 2]
    assert len(result) == 4


def test_single_element_k1():
    assert sliding_window_median([42], 1) == [42]


def test_k_equals_length_odd():
    # median of [1,3,5] is 3
    assert sliding_window_median([1, 3, 5], 3) == [3]


def test_k_equals_length_even():
    # median of [1,2,3,4] → (2+3)/2 = 2.5
    result = sliding_window_median([1, 2, 3, 4], 4)
    assert result == [2.5]
    assert isinstance(result[0], float)


def test_odd_window_classic():
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1, -1, -1, 3, 5, 6]
    assert len(result) == 6


def test_even_window_averages():
    result = sliding_window_median([1, 2, 3, 4], 2)
    assert result == [1.5, 2.5, 3.5]
    for val in result:
        assert isinstance(val, float)


def test_even_window_larger():
    # windows of size 4 over [1,2,3,4,5]
    # [1,2,3,4] → 2.5,  [2,3,4,5] → 3.5
    result = sliding_window_median([1, 2, 3, 4, 5], 4)
    assert result == [2.5, 3.5]


def test_duplicates():
    # [2,2,2] window size 3 → median 2
    result = sliding_window_median([2, 2, 2, 2], 3)
    assert result == [2, 2]


def test_negative_and_float_values():
    result = sliding_window_median([-3.0, -1.0, 0.0, 1.0, 3.0], 3)
    # windows: [-3,-1,0]→-1, [-1,0,1]→0, [0,1,3]→1
    assert result == [-1.0, 0.0, 1.0]


def test_all_identical_elements():
    result = sliding_window_median([7, 7, 7, 7, 7], 3)
    assert result == [7, 7, 7]


def test_result_length():
    nums = list(range(10))
    k = 4
    result = sliding_window_median(nums, k)
    assert len(result) == len(nums) - k + 1
