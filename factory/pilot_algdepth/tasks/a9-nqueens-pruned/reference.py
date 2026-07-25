def count_n_queens_solutions(n: int) -> int:
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 0:
        raise ValueError("n must be non-negative")

    occupied_columns = set()
    occupied_down_diagonals = set()
    occupied_up_diagonals = set()

    def search(row: int) -> int:
        if row == n:
            return 1

        total = 0
        for col in range(n):
            down_diagonal = row - col
            up_diagonal = row + col

            if (
                col in occupied_columns
                or down_diagonal in occupied_down_diagonals
                or up_diagonal in occupied_up_diagonals
            ):
                continue

            occupied_columns.add(col)
            occupied_down_diagonals.add(down_diagonal)
            occupied_up_diagonals.add(up_diagonal)

            total += search(row + 1)

            occupied_up_diagonals.remove(up_diagonal)
            occupied_down_diagonals.remove(down_diagonal)
            occupied_columns.remove(col)

        return total

    return search(0)
