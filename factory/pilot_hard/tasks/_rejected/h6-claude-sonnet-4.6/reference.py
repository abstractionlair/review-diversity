import bisect
from collections import defaultdict


class Leaderboard:
    """
    Time-windowed leaderboard with score history and rollback support.

    Internal structure:
      _records: dict[player -> sorted list of (timestamp, score)]
                sorted by timestamp ascending; same-timestamp entries
                are overwritten in place.
    """

    def __init__(self):
        # player -> list of (timestamp, score), sorted by timestamp ascending
        self._records = defaultdict(list)

    # ------------------------------------------------------------------ helpers

    def _score_at(self, player: str, t: int) -> int:
        """
        Return the player's effective score at logical time t:
        the score from the latest record with timestamp <= t.
        Returns 0 if no such record exists.
        Assumes player exists in _records.
        """
        entries = self._records[player]
        # entries is sorted by timestamp; find rightmost ts <= t
        # bisect_right on timestamps: find insertion point for (t+1,)
        # We store tuples (ts, score); bisect on first element.
        lo, hi = 0, len(entries)
        while lo < hi:
            mid = (lo + hi) // 2
            if entries[mid][0] <= t:
                lo = mid + 1
            else:
                hi = mid
        # lo-1 is the index of the last entry with ts <= t
        idx = lo - 1
        if idx < 0:
            return 0
        return entries[idx][1]

    def _set_record(self, player: str, score: int, timestamp: int) -> None:
        """
        Insert or overwrite the record for player at timestamp.
        Maintains the sorted-by-timestamp invariant.
        """
        entries = self._records[player]
        # Binary search for existing entry at this timestamp
        lo, hi = 0, len(entries)
        while lo < hi:
            mid = (lo + hi) // 2
            if entries[mid][0] < timestamp:
                lo = mid + 1
            elif entries[mid][0] > timestamp:
                hi = mid
            else:
                # exact match: overwrite
                entries[mid] = (timestamp, score)
                return
        # No existing entry at timestamp: insert at position lo
        entries.insert(lo, (timestamp, score))

    # ------------------------------------------------------------------ public

    def record(self, player: str, score: int, timestamp: int) -> None:
        """Record an absolute score for player at timestamp."""
        self._set_record(player, score, timestamp)

    def top(self, n: int, since: int, until: int) -> list:
        """
        Return top n players by effective score within [since, until].
        Effective score = score from latest record with since <= ts <= until.
        Ties broken by player name ascending.
        """
        if n == 0:
            return []

        candidates = []
        for player, entries in self._records.items():
            # Find the latest record with timestamp in [since, until]
            # First, find the last entry with ts <= until
            lo, hi = 0, len(entries)
            while lo < hi:
                mid = (lo + hi) // 2
                if entries[mid][0] <= until:
                    lo = mid + 1
                else:
                    hi = mid
            idx = lo - 1  # last entry with ts <= until
            if idx < 0:
                continue
            ts, score = entries[idx]
            if ts < since:
                continue  # latest-in-window record is before since
            candidates.append((player, score))

        # Sort: descending score, ascending name for ties
        candidates.sort(key=lambda x: (-x[1], x[0]))
        return candidates[:n]

    def delta(self, player: str, t1: int, t2: int) -> int:
        """
        Return score change for player between t1 and t2.
        Score at t is the latest record with ts <= t (0 if none).
        Raises KeyError if player has never been recorded.
        """
        if player not in self._records:
            raise KeyError(player)
        score_t1 = self._score_at(player, t1)
        score_t2 = self._score_at(player, t2)
        return score_t2 - score_t1

    def rollback(self, timestamp: int) -> None:
        """
        Remove all records with ts > timestamp.
        Players with no remaining records are removed entirely.
        """
        to_delete = []
        for player, entries in self._records.items():
            # Remove all entries with ts > timestamp
            # Find first index where ts > timestamp
            lo, hi = 0, len(entries)
            while lo < hi:
                mid = (lo + hi) // 2
                if entries[mid][0] <= timestamp:
                    lo = mid + 1
                else:
                    hi = mid
            # lo is the first index with ts > timestamp
            del entries[lo:]
            if not entries:
                to_delete.append(player)
        for player in to_delete:
            del self._records[player]
