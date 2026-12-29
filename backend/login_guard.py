"""Blocks an account's login for a while after too many wrong passwords (US1.1.3).

The counters live in the memory of the backend: they are lost when it restarts and
are not shared between several backend instances. This is enough for this project,
which runs one backend container.
"""
import threading
import time

MAX_FAILURES = 5
LOCK_SECONDS = 15 * 60


class LoginGuard:
    def __init__(self, max_failures=MAX_FAILURES, lock_seconds=LOCK_SECONDS, clock=time.monotonic):
        self.max_failures = max_failures
        self.lock_seconds = lock_seconds
        self.clock = clock
        self._entries = {}  # email -> (number of failures in a row, time of the last failure)
        self._mutex = threading.Lock()

    @staticmethod
    def _key(email):
        return email.strip().lower()

    def _remove_expired(self):
        limit = self.clock() - self.lock_seconds
        for key in [k for k, (_, last) in self._entries.items() if last <= limit]:
            del self._entries[key]

    def seconds_left(self, email):
        """How long this email is still blocked (0 = not blocked)."""
        with self._mutex:
            self._remove_expired()
            failures, last = self._entries.get(self._key(email), (0, 0))
            if failures < self.max_failures:
                return 0
            return max(1, int(last + self.lock_seconds - self.clock()))

    def record_failure(self, email):
        with self._mutex:
            self._remove_expired()
            failures, _ = self._entries.get(self._key(email), (0, 0))
            self._entries[self._key(email)] = (failures + 1, self.clock())

    def reset(self, email):
        with self._mutex:
            self._entries.pop(self._key(email), None)

    def clear(self):
        with self._mutex:
            self._entries.clear()


login_guard = LoginGuard()
