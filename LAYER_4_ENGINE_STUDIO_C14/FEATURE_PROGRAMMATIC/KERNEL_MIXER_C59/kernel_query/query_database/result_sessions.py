"""Coordinate public SQL sessions with publication on the owning connection."""

from contextlib import contextmanager
from threading import Condition, RLock

from ...errors import WorkbenchUnavailableError
from ...query_results import QueryResults
from ._query_store_access import QueryStoreAccess


class _LateRun(RuntimeError):
    """Restart publication to include a Result retained during staging."""


class ResultSession(QueryStoreAccess, QueryResults):
    def __init__(self, owner, connection):
        self._connection = connection
        self._available = True
        self._lock = RLock()
        self._results = {}
        self.inline_result_limit_bytes = owner.inline_result_limit_bytes

    def _prune_query_log(self):
        """Leave physical query-log expiry to the ordered owner."""


class ResultSessions:
    def __init__(self, connections):
        self._condition = Condition()
        self._idle = connections
        self._active = 0
        self._paused = False
        self._closed = False
        self._revision = 0
        self._publication_revision = None

    @contextmanager
    def lease(self, owner):
        with self._condition:
            self._condition.wait_for(
                lambda: self._closed or (self._idle and not self._paused)
            )
            if self._closed or not owner._available:
                raise WorkbenchUnavailableError("Project database unavailable")
            connection = self._idle.pop()
            self._active += 1
            session = ResultSession(owner, connection)
        try:
            yield session
        finally:
            with self._condition:
                if not session._available:
                    owner._available = False
                self._active -= 1
                self._idle.append(connection)
                self._condition.notify_all()

    def retain(self, owner, session, query_id):
        with self._condition:
            owner._results[query_id] = session._results[query_id]
            self._revision += 1

    @contextmanager
    def exclusive(self):
        with self._condition:
            self._paused = True
            self._condition.wait_for(lambda: not self._active)
        try:
            yield
        finally:
            self._resume()

    def _resume(self):
        with self._condition:
            self._paused = False
            self._condition.notify_all()

    def publish(self, operation):
        """Publish under the writer lock, closing Run admission for a retry."""
        with self._condition:
            self._publication_revision = self._revision
        try:
            try:
                return operation()
            except _LateRun:
                self._publication_revision = None
                return operation()
        finally:
            self._publication_revision = None
            self._resume()

    def seal(self):
        with self._condition:
            if self._publication_revision is None:
                return
            self._paused = True
            self._condition.wait_for(lambda: not self._active)
            if self._publication_revision != self._revision:
                raise _LateRun()

    @staticmethod
    def needs_rebase(error):
        return isinstance(error, _LateRun)

    def prune_expired(self, owner):
        if not owner._lock.acquire(blocking=False):
            return
        try:
            owner._prune_query_log()
            with self._condition:
                retained = owner._retained_result_tables(expire=True)
                needed = len(retained) != len(owner._results)
            if needed:
                with self.exclusive():
                    owner.prune_results()
        finally:
            owner._lock.release()

    def close(self):
        with self._condition:
            self._closed = True
            self._condition.notify_all()
            self._condition.wait_for(lambda: not self._active)
            for connection in self._idle:
                connection.close()
            self._idle.clear()
