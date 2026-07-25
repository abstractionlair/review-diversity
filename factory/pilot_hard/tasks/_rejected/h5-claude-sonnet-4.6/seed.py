from collections import defaultdict


class Leaderboard:
    """
    Time-windowed leaderboard.

    Each player accumulates score entries (value, timestamp). Queries
    specify a 'now' timestamp; only entries with entry.timestamp >= now - window
    contribute to a player's score.
    """

    def __init__(self, window: int):
        self._window = window
        # player -> list of (timestamp, score) in insertion order
        self._entries: dict[str, list[tuple[int, int]]] = defaultdict(list)
        # player -> most recently recorded timestamp (across all time)
        self._latest_ts: dict[str, int] = {}

    def _in_window(self, entry_ts: int, query_ts: int) -> bool:
        return entry_ts >= query_ts - self._window

    def _windowed_entries(self, player: str, query_ts: int) -> list[tuple[int, int]]:
        """Return all (timestamp, score) entries for player within the window."""
        return [
            (ts, sc)
            for ts, sc in self._entries[player]
            if self._in_window(ts, query_ts)
        ]

    def _windowed_score(self, player: str, query_ts: int) -> int:
        return sum(sc for _, sc in self._windowed_entries(player, query_ts))

    def _most_recent_in_window_ts(self, player: str, query_ts: int) -> int:
        """
        Return the most recent timestamp for a player, used in tie-breaking.
        The player must have at least one in-window entry.
        """
        # Use the cached latest timestamp for this player as a fast path.
        # If the latest timestamp is in the window, it is the most recent one.
        latest = self._latest_ts[player]
        if self._in_window(latest, query_ts):
            return latest
        # Otherwise fall back to scanning in-window entries.
        return max(ts for ts, _ in self._windowed_entries(player, query_ts))

    def record(self, player: str, score: int, timestamp: int) -> None:
        """Append a score entry for player at the given timestamp."""
        self._entries[player].append((timestamp, score))
        # Track the globally latest timestamp seen for this player.
        if player not in self._latest_ts or timestamp > self._latest_ts[player]:
            self._latest_ts[player] = timestamp

    def player_score(self, player: str, timestamp: int) -> int:
        """Return the sum of in-window scores for player at query timestamp."""
        if player not in self._entries:
            return 0
        return self._windowed_score(player, timestamp)

    def remove_player(self, player: str) -> None:
        """Delete all history for player (no-op if player unknown)."""
        if player in self._entries:
            del self._entries[player]
            # Clean up the latest-timestamp cache as well.
            if player in self._latest_ts:
                del self._latest_ts[player]

    def top(self, k: int, timestamp: int) -> list[str]:
        """
        Return the top-k players by windowed score, descending.

        Tie-breaking:
          1. Higher windowed score wins.
          2. Lower most-recent in-window timestamp wins (reached score first).
          3. Alphabetically earlier name wins.
        """
        eligible = []
        for player in self._entries:
            score = self._windowed_score(player, timestamp)
            if score > 0:
                recent_ts = self._most_recent_in_window_ts(player, timestamp)
                eligible.append((player, score, recent_ts))

        # Sort: descending score, ascending recent_ts, ascending name
        eligible.sort(key=lambda x: (-x[1], x[2], x[0]))

        return [player for player, _, _ in eligible[:k]]
