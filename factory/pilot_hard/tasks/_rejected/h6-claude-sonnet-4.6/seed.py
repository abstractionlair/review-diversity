from collections import defaultdict


class Leaderboard:
    """
    Time-windowed leaderboard with score history and rollback support.

    Tracks player scores across logical timestamps. Supports windowed
    top-N queries, score delta computation, and history rollback.
    """

    def __init__(self):
        # player -> list of (timestamp, score), kept sorted by timestamp
        self._records = defaultdict(list)

    def _score_at(self, player: str, t: int) -> int:
        """
        Return the player's score at logical time t: the score from the
        most recent record with timestamp <= t. Returns 0 if no such
        record exists.
        """
        entries = self._records[player]
        lo, hi = 0, len(entries)
        while lo < hi:
            mid = (lo + hi) // 2
            if entries[mid][0] <= t:
                lo = mid + 1
            else:
                hi = mid
        idx = lo - 1
        if idx < 0:
            return 0
        return entries[idx][1]

    def _insert_sorted(self, player: str, score: int, timestamp: int) -> None:
        """
        Append a new record for player at timestamp, maintaining sort order.
        Records are appended assuming timestamps arrive in increasing order.
        """
        entries = self._records[player]
        entries.append((timestamp, score))

    def record(self, player: str, score: int, timestamp: int) -> None:
        """Record an absolute score for player at timestamp."""
        self._insert_sorted(player, score, timestamp)

    def top(self, n: int, since: int, until: int) -> list:
        """
        Return the top n players by effective score in the window [since, until].
        Effective score is the score from the latest record with timestamp in
        [since, until]. Ties are broken by player name in ascending order.
        """
        if n == 0:
            return []

        candidates = []
        for player, entries in self._records.items():
            lo, hi = 0, len(entries)
            while lo < hi:
                mid = (lo + hi) // 2
                if entries[mid][0] <= until:
                    lo = mid + 1
                else:
                    hi = mid
            idx = lo - 1
            if idx < 0:
                continue
            ts, score = entries[idx]
            if ts < since:
                continue
            candidates.append((player, score))

        candidates.sort(key=lambda x: (-x[1], x[0]))
        return candidates[:n]

    def delta(self, player: str, t1: int, t2: int) -> int:
        """
        Return the change in score for player between timestamps t1 and t2.
        Raises KeyError if the player has never been recorded.
        """
        if player not in self._records:
            raise KeyError(player)
        score_t1 = self._score_at(player, t1)
        score_t2 = self._score_at(player, t2)
        return score_t2 - score_t1

    def rollback(self, timestamp: int) -> None:
        """
        Discard all records with timestamp strictly greater than the given value.
        Players whose entire history is removed are deleted from the leaderboard.
        """
        to_delete = []
        for player, entries in self._records.items():
            lo, hi = 0, len(entries)
            while lo < hi:
                mid = (lo + hi) // 2
                if entries[mid][0] <= timestamp:
                    lo = mid + 1
                else:
                    hi = mid
            del entries[lo:]
            if not entries:
                to_delete.append(player)
        for player in to_delete:
            del self._records[player]
