"""Thread-safe cancellation registry for background workflow tasks.

When a session is cancelled via the API, its ID is added here.
The streaming workflow checks this set between every node execution
and aborts early if its session is present.
"""
import threading

_lock = threading.Lock()
_cancelled: set[str] = set()


def request_cancel(session_id: str) -> None:
    """Mark a session as cancelled."""
    with _lock:
        _cancelled.add(session_id)


def is_cancelled(session_id: str) -> bool:
    """Return True if the session has been cancelled."""
    with _lock:
        return session_id in _cancelled


def clear(session_id: str) -> None:
    """Remove a session from the registry (call after workflow ends)."""
    with _lock:
        _cancelled.discard(session_id)
