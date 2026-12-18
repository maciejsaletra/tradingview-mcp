"""TTL store of seen (id, event) pairs, optionally persisted to sqlite."""

from __future__ import annotations

import sqlite3
import threading
import time
from collections.abc import Callable

Key = tuple[str, str]


class DedupeStore:
    """Remembers (id, event) pairs for ``ttl_s`` seconds.

    With ``sqlite_path`` set, entries are written through to a sqlite file and
    reloaded on start, so a restart does not re-send alerts. The clock must be
    wall-clock time (epoch seconds) for persisted expiries to stay meaningful.
    """

    def __init__(
        self,
        ttl_s: float,
        clock: Callable[[], float] = time.time,
        sqlite_path: str | None = None,
    ) -> None:
        self._ttl_s = ttl_s
        self._clock = clock
        self._lock = threading.Lock()
        self._seen: dict[Key, float] = {}
        self._db: sqlite3.Connection | None = None
        if sqlite_path:
            self._db = sqlite3.connect(sqlite_path, check_same_thread=False)
            self._db.execute(
                "CREATE TABLE IF NOT EXISTS seen ("
                "id TEXT NOT NULL, event TEXT NOT NULL, expires_at REAL NOT NULL, "
                "PRIMARY KEY (id, event))"
            )
            now = self._clock()
            self._db.execute("DELETE FROM seen WHERE expires_at <= ?", (now,))
            self._db.commit()
            for row_id, event, expires_at in self._db.execute(
                "SELECT id, event, expires_at FROM seen"
            ):
                self._seen[(row_id, event)] = expires_at

    def check_and_add(self, alert_id: str, event: str) -> bool:
        """Record the pair. Returns True if it is new, False if a duplicate."""
        key = (alert_id, event)
        with self._lock:
            now = self._clock()
            self._purge(now)
            if key in self._seen:
                return False
            expires_at = now + self._ttl_s
            self._seen[key] = expires_at
            if self._db is not None:
                self._db.execute(
                    "INSERT OR REPLACE INTO seen (id, event, expires_at) VALUES (?, ?, ?)",
                    (alert_id, event, expires_at),
                )
                self._db.commit()
            return True

    def contains(self, alert_id: str, event: str) -> bool:
        with self._lock:
            expires_at = self._seen.get((alert_id, event))
            return expires_at is not None and expires_at > self._clock()

    def discard(self, alert_id: str, event: str) -> None:
        """Forget a pair (used when delivery failed, so a re-send is allowed)."""
        with self._lock:
            self._seen.pop((alert_id, event), None)
            if self._db is not None:
                self._db.execute(
                    "DELETE FROM seen WHERE id = ? AND event = ?", (alert_id, event)
                )
                self._db.commit()

    def __len__(self) -> int:
        with self._lock:
            self._purge(self._clock())
            return len(self._seen)

    def close(self) -> None:
        with self._lock:
            if self._db is not None:
                self._db.close()
                self._db = None

    def _purge(self, now: float) -> None:
        expired = [key for key, expires_at in self._seen.items() if expires_at <= now]
        if not expired:
            return
        for key in expired:
            del self._seen[key]
        if self._db is not None:
            self._db.execute("DELETE FROM seen WHERE expires_at <= ?", (now,))
            self._db.commit()
