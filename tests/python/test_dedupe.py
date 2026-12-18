from __future__ import annotations

from pathlib import Path

from relay_testutils import ManualClock

from relay.app.dedupe import DedupeStore
from relay.app.ratelimit import RequestRateLimiter, SlidingWindowLimiter


def test_first_seen_then_duplicate() -> None:
    store = DedupeStore(ttl_s=60, clock=ManualClock())
    assert store.check_and_add("a", "open") is True
    assert store.check_and_add("a", "open") is False
    assert store.contains("a", "open")


def test_same_id_different_event_is_not_duplicate() -> None:
    store = DedupeStore(ttl_s=60, clock=ManualClock())
    assert store.check_and_add("a", "open")
    assert store.check_and_add("a", "tp1")
    assert store.check_and_add("b", "open")
    assert len(store) == 3


def test_ttl_expiry() -> None:
    clock = ManualClock()
    store = DedupeStore(ttl_s=60, clock=clock)
    store.check_and_add("a", "open")
    clock.advance(59)
    assert store.check_and_add("a", "open") is False
    clock.advance(2)
    assert not store.contains("a", "open")
    assert store.check_and_add("a", "open") is True


def test_discard_allows_resend() -> None:
    store = DedupeStore(ttl_s=60, clock=ManualClock())
    store.check_and_add("a", "open")
    store.discard("a", "open")
    assert store.check_and_add("a", "open") is True


def test_sqlite_persists_across_restart(tmp_path: Path) -> None:
    clock = ManualClock()
    path = str(tmp_path / "dedupe.sqlite3")
    first = DedupeStore(ttl_s=60, clock=clock, sqlite_path=path)
    assert first.check_and_add("a", "open")
    assert first.check_and_add("a", "tp1")
    first.discard("a", "tp1")
    first.close()

    second = DedupeStore(ttl_s=60, clock=clock, sqlite_path=path)
    assert second.check_and_add("a", "open") is False
    assert second.check_and_add("a", "tp1") is True
    second.close()

    clock.advance(61)
    third = DedupeStore(ttl_s=60, clock=clock, sqlite_path=path)
    assert third.check_and_add("a", "open") is True
    third.close()


def test_sliding_window_limiter() -> None:
    clock = ManualClock()
    limiter = SlidingWindowLimiter(limit=2, window_s=10, clock=clock)
    assert limiter.allow("ip")
    clock.advance(4)
    assert limiter.allow("ip")
    assert not limiter.allow("ip")
    assert limiter.allow("other")
    clock.advance(6.5)  # first hit (t=0) has left the window, second (t=4) has not
    assert limiter.allow("ip")
    assert not limiter.allow("ip")


def test_request_limiter_global_cap() -> None:
    clock = ManualClock()
    limiter = RequestRateLimiter(per_ip_max=2, global_max=3, window_s=10, clock=clock)
    assert limiter.allow("a") and limiter.allow("a")
    assert not limiter.allow("a")  # per-IP limit; does not consume global budget
    assert limiter.allow("b")
    assert not limiter.allow("c")  # global limit reached
    clock.advance(11)
    assert limiter.allow("c")
