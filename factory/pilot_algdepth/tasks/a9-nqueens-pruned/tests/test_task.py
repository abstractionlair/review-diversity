import time

import pytest

from solution import count_n_queens_solutions


def test_empty_board_has_one_solution():
    assert count_n_queens_solutions(0) == 1


def test_single_queen_board_has_one_solution():
    assert count_n_queens_solutions(1) == 1


@pytest.mark.parametrize("n", [2, 3])
def test_two_and_three_have_no_solutions(n):
    assert count_n_queens_solutions(n) == 0


def test_four_by_four_standard_value():
    assert count_n_queens_solutions(4) == 2


def test_five_by_five_standard_value():
    assert count_n_queens_solutions(5) == 10


def test_six_by_six_standard_value():
    assert count_n_queens_solutions(6) == 4


def test_seven_by_seven_standard_value():
    assert count_n_queens_solutions(7) == 40


def test_eight_by_eight_standard_value():
    assert count_n_queens_solutions(8) == 92


@pytest.mark.parametrize("n", [-1, -5])
def test_negative_integer_rejected(n):
    with pytest.raises(ValueError):
        count_n_queens_solutions(n)


@pytest.mark.parametrize("n", ["4", 4.0, None, True, False])
def test_non_integer_rejected(n):
    with pytest.raises(TypeError):
        count_n_queens_solutions(n)


def test_nine_by_nine_value_and_performance():
    start = time.perf_counter()
    result = count_n_queens_solutions(9)
    elapsed = time.perf_counter() - start

    assert result == 352
    assert elapsed < 1.0, f"count_n_queens_solutions(9) took {elapsed:.3f}s"
