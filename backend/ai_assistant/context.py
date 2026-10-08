"""Request-scoped UI context backed by the existing Django session at the API edge."""

from contextlib import contextmanager
from contextvars import ContextVar
from copy import deepcopy
from collections.abc import Iterator

_state: ContextVar[dict | None] = ContextVar("ai_assistant_state", default=None)


@contextmanager
def use_context(state: dict) -> Iterator[None]:
    """Scope mutable state to one chat request, including concurrent requests."""
    token = _state.set(state)
    try:
        yield
    finally:
        _state.reset(token)


def get_ui_state() -> dict:
    """Return reported UI state, trusted previous results, and unconfirmed requests.

    Unknown fields remain null. Pending actions are not claimed to have executed.
    Outside a chat request, a frontend/session-state provider is still required.
    """
    state = _state.get()
    if state is None:
        raise NotImplementedError("get_ui_state requires frontend/session-state context.")
    reported = state.get("ui_state", {})
    return deepcopy({
        "selected_area": reported.get("selected_area"),
        "sa2_code": reported.get("sa2_code"),
        "year": reported.get("year"),
        "active_factors": reported.get("active_factors"),
        "state_source": "frontend_reported" if reported else "not_reported",
        "previous_recommendations": state.get("previous_recommendations"),
        "pending_actions": state.get("pending_actions", []),
    })
