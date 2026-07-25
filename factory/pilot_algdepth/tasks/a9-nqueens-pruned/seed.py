from itertools import permutations


def count_n_queens_solutions(n: int) -> int:
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 0:
        raise ValueError("n must be non-negative")

    total = 0
    for columns in permutations(range(n)):
        if _is_arrangement_acceptable(columns):
            total += 1
    return total


def _is_arrangement_acceptable(columns):
    positions = [(row, col) for row, col in enumerate(columns)]
    matches = 0

    for left in range(len(positions) - 1):
        first = positions[left]
        for right in range(left + 1, len(positions)):
            if _share_diagonal(first, positions[right]):
                matches += 1

    return matches == 0


def _share_diagonal(first, second):
    first_row, first_col = first
    second_row, second_col = second
    return abs(first_row - second_row) == abs(first_col - second_col)
