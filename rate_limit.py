"""Per-visitor request limits for the hosted demo.

Every search on the live site costs a Gemini call, and the free key is
shared by everyone using the demo, so one visitor (or one script) could
use the day's quota before a real student got a turn. This keeps a small
counter per address in memory.

The Vercel function runs as short-lived instances, so the count is per
instance: it is a speed bump that stops a single address hammering the
site, not a wall. Normal use never comes near the limit.
"""
import time
from collections import deque


class SlidingWindow:
    """Allow `limit` calls per key in any `window_seconds` stretch."""

    def __init__(self, limit, window_seconds, clock=time.monotonic, max_keys=2000):
        self.limit = int(limit)
        self.window = float(window_seconds)
        self._clock = clock
        self._max_keys = int(max_keys)
        self._hits = {}

    def _recent(self, key):
        now = self._clock()
        hits = self._hits.get(key)
        if hits is None:
            return deque(), now
        while hits and now - hits[0] >= self.window:
            hits.popleft()
        return hits, now

    def allow(self, key):
        """Count one call. False means the caller is over the limit."""
        hits, now = self._recent(key)
        if len(hits) >= self.limit:
            self._hits[key] = hits
            return False
        hits.append(now)
        self._hits[key] = hits
        if len(self._hits) > self._max_keys:
            excess = len(self._hits) - self._max_keys
            for old in list(self._hits)[:excess]:
                self._hits.pop(old, None)
        return True

    def retry_after(self, key):
        """Seconds until this key may call again; 0 when it may call now."""
        hits, now = self._recent(key)
        if len(hits) < self.limit:
            return 0
        return max(1, int(round(self.window - (now - hits[0]))))


def client_ip(forwarded_for, remote_addr, default="unknown"):
    """The visitor's address, as far as the proxy in front tells us."""
    if forwarded_for:
        first = forwarded_for.split(",")[0].strip()
        if first:
            return first
    return remote_addr or default
