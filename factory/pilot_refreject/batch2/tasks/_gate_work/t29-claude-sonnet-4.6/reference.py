class IntervalSet:
    """Maintains a canonical set of non-overlapping, non-adjacent closed intervals."""

    def __init__(self):
        self._intervals: list[tuple[int, int]] = []

    def add(self, lo: int, hi: int) -> None:
        """Add the closed interval [lo, hi] to the set, merging as necessary."""
        if lo > hi:
            raise ValueError(f"Invalid interval: lo ({lo}) > hi ({hi})")

        new_lo = lo
        new_hi = hi
        merged = []
        inserted = False

        for (a, b) in self._intervals:
            # Check if [a,b] and [new_lo, new_hi] should be merged.
            # They should merge if they overlap or are adjacent (gap <= 1).
            if b < new_lo - 1:
                # Current interval ends strictly before new one starts (with gap)
                merged.append((a, b))
            elif a > new_hi + 1:
                # Current interval starts strictly after new one ends (with gap)
                if not inserted:
                    merged.append((new_lo, new_hi))
                    inserted = True
                merged.append((a, b))
            else:
                # Overlap or adjacent: absorb into new interval
                new_lo = min(new_lo, a)
                new_hi = max(new_hi, b)

        if not inserted:
            merged.append((new_lo, new_hi))

        self._intervals = merged

    def intervals(self) -> list[tuple[int, int]]:
        """Return the canonical sorted list of intervals."""
        return list(self._intervals)

    def contains_point(self, x: int) -> bool:
        """Return True if x is covered by any interval."""
        for (a, b) in self._intervals:
            if a <= x <= b:
                return True
        return False

    def contains_interval(self, lo: int, hi: int) -> bool:
        """
        Return True if [lo, hi] is completely covered by a single stored interval.
        Raises ValueError if lo > hi.
        """
        if lo > hi:
            raise ValueError(f"Invalid interval: lo ({lo}) > hi ({hi})")
        for (a, b) in self._intervals:
            if a <= lo and hi <= b:
                return True
        return False

    def total_length(self) -> int:
        """Return the total number of integers covered by all intervals."""
        return sum(b - a + 1 for (a, b) in self._intervals)
