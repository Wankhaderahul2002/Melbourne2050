"""Request-scoped UI context backed by the existing Django session at the API edge."""

from contextlib import contextmanager
from contextvars import ContextVar
from copy import deepcopy
from collections.abc import Iterator

_state: ContextVar[dict | None] = ContextVar("ai_assistant_state", default=None)
UI_DEFAULTS = {"selected_area": None, "sa2_code": None, "year": None, "active_factors": []}


def apply_ui_action(action: dict) -> None:
    """Record requested state; frontend snapshots remain the confirmation source."""
    state = _state.get()
    if state is None:
        return
    name, parameters = action["action"], action["parameters"]
    if name in {"update_preference", "set_factor_importance", "set_hard_limit"}:
        # The service records the pending action. Preferences stay frontend-reported
        # until the next snapshot; do not create a fictitious area/year selection.
        return
    requested = state.setdefault("requested_ui_state", deepcopy(state.get("ui_state", UI_DEFAULTS)))
    if name == "select_area":
        requested.update(selected_area=parameters["area"], sa2_code=parameters["sa2_code"])
    elif name == "set_year":
        requested["year"] = parameters["year"]
    elif name == "set_active_factors":
        requested["active_factors"] = list(parameters["factors"])
    elif name == "show_top_areas":
        requested["year"] = parameters["year"]
    elif name == "reset_view":
        state["requested_ui_state"] = deepcopy(UI_DEFAULTS)
        state["ui_state"] = {}
        state["pending_actions"] = []
        state.pop("previous_recommendations", None)
        state.pop("area_clarification", None)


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
    Outside a chat request, fields are unknown. Requested state is never confirmation.
    """
    state = _state.get() or {}
    reported = state.get("ui_state", {})
    frontend = state.get("frontend_context") or {}
    current = state.get("requested_ui_state", reported)
    return deepcopy({
        "selected_area": current.get("selected_area"),
        "sa2_code": current.get("sa2_code"),
        "year": current.get("year", frontend.get("year")),
        "active_factors": current.get("active_factors", frontend.get("selected_factors")),
        "preferences": frontend.get("preferences", {}),
        "importance": frontend.get("importance", {}),
        "hard_limits": frontend.get("hard_limits", {}),
        "frontend_context": frontend,
        "state_source": "server_requested" if "requested_ui_state" in state else "frontend_reported" if reported or frontend else "not_reported",
        "reported_ui_state": reported,
        "previous_recommendations": state.get("previous_recommendations"),
        "pending_actions": state.get("pending_actions", []),
    })
