"""Validated UI requests using the explorer's configuration; no scoring or writes."""

from copy import deepcopy
import math

if __package__:
    from .constants import FACTOR_ALIASES
    from .context import get_ui_state
    from .validators import validate_number
else:
    # Preserve the existing standalone framework-test entry point.
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from constants import FACTOR_ALIASES
    from context import get_ui_state
    from validators import validate_number

from core.liveability_v3_content import get_liveability_v3_config


FILTER_ACTION_SCHEMAS = {
    "update_preference": {"factor", "updates"},
    "set_factor_importance": {"factor", "importance"},
    "set_hard_limit": {"key", "value"},
}
PREFERENCE_FIELDS = {"match_type", "option_key", "target_position", "user_value"}
# RequirementsPanel.vue currently defines these slider bounds in the frontend,
# rather than in the config API. Mirror that existing contract here; do not change
# the shared configuration or infer new ranges from data. See FILTER_ACTIONS.md.
PREFERENCE_CONTROLS = {
    "housing": {"min": 500, "max": 2000, "step": 50},
    "healthcare": {"min": 5, "max": 25, "step": 5},
    "position": {"min": 0, "max": 100, "step": 5},
}


def factor_config(factor, config=None):
    if not isinstance(factor, str):
        raise ValueError("Choose a supported factor.")
    key = FACTOR_ALIASES.get(factor, factor)
    for entry in (config or get_liveability_v3_config())["factors"]:
        if entry["key"] == key:
            return entry
    raise ValueError("Choose a supported factor.")


def _number_in_range(value, bounds, *, slider=False):
    validate_number(value, "preference")
    if not bounds["min"] <= value <= bounds["max"]:
        raise ValueError("The preference is outside the supported control range.")
    if slider and "step" in bounds:
        steps = (value - bounds["min"]) / bounds["step"]
        if not math.isclose(steps, round(steps), abs_tol=1e-9):
            raise ValueError("Choose a value supported by the preference slider.")


def preference_patch(factor, updates, current):
    """Validate a merge, resolving configured options without guessing their values."""
    config = get_liveability_v3_config()
    entry = factor_config(factor, config)
    key = entry["key"]
    if not isinstance(updates, dict) or not updates or updates.keys() - PREFERENCE_FIELDS:
        raise ValueError("Supply supported preference fields.")
    patch = deepcopy(updates)
    if not isinstance(current, dict):
        raise ValueError("Report the current preferences before requesting an update.")
    if patch.get("option_key") is not None:
        # Reuse the configuration query already used by the explorer.
        from core.liveability_v3_service import get_liveability_v3_config as configured_config
        options = factor_config(key, config if key == "population" else configured_config()).get("options", [])
        option = next((item for item in options if item["key"] == patch["option_key"]), None)
        if option is None:
            raise ValueError("Choose an existing preference option.")
        derived = {"match_type": entry["match_type"], "target_position": option["target_position"],
                   "user_value": option.get("user_value")}
        if any(field in patch and patch[field] != value for field, value in derived.items()):
            raise ValueError("Preference values must agree with the chosen option.")
        patch.update(derived)
    elif "target_position" in patch or "match_type" in patch:
        # A numeric slider edit no longer represents the previous named option.
        patch.setdefault("option_key", None)
    merged = {**current, **patch}
    method = merged.get("match_type")
    controls = PREFERENCE_CONTROLS
    if method == "at_most" and key in {"housing", "healthcare"}:
        _number_in_range(merged.get("user_value"), controls[key], slider=True)
        if merged.get("target_position") is not None or merged.get("option_key") is not None:
            raise ValueError("A native-unit maximum cannot also set a position or option.")
    elif method == "closest" and key != "housing":
        _number_in_range(merged.get("target_position"), controls["position"], slider=merged.get("option_key") is None)
        if merged.get("user_value") is not None:
            raise ValueError("A position preference cannot also set a native-unit maximum.")
    else:
        raise ValueError("Unsupported preference matching rule.")
    return key, patch


def validate_filter_parameters(name, parameters):
    """Validate action structure independently of the current frontend snapshot."""
    if name not in FILTER_ACTION_SCHEMAS or not isinstance(parameters, dict) or set(parameters) != FILTER_ACTION_SCHEMAS[name]:
        raise ValueError("Unsupported filter action.")
    config = get_liveability_v3_config()
    if name == "set_hard_limit":
        definition = next((item for item in config["filters"] if item["key"] == parameters["key"]), None)
        if definition is None or definition["operator"] != "lte":
            raise ValueError("Choose a supported maximum limit.")
        value = parameters["value"]
        if value is not None:
            validate_number(value, "limit")
            if value < 0:
                raise ValueError("Limits cannot be negative.")
        return
    entry = factor_config(parameters["factor"], config)
    if parameters["factor"] != entry["key"]:
        raise ValueError("Action factors must be canonical.")
    if name == "set_factor_importance":
        importance = parameters["importance"]
        bounds = entry["importance"]
        if type(importance) is not int or not bounds["min"] <= importance <= bounds["max"]:
            raise ValueError("Choose an existing importance level.")
    else:
        updates = parameters["updates"]
        if not isinstance(updates, dict) or not updates or updates.keys() - PREFERENCE_FIELDS:
            raise ValueError("Invalid preference fields.")
        methods = {entry["match_type"]} | ({"at_most"} if entry["key"] == "healthcare" else set())
        if "match_type" in updates and (not isinstance(updates["match_type"], str) or updates["match_type"] not in methods):
            raise ValueError("Unsupported matching rule.")
        if "option_key" in updates and updates["option_key"] is not None and not isinstance(updates["option_key"], str):
            raise ValueError("Invalid option key.")
        for field in ("user_value", "target_position"):
            if field in updates and updates[field] is not None:
                bounds_key = entry["key"] if field == "user_value" else "position"
                if bounds_key not in PREFERENCE_CONTROLS:
                    raise ValueError("This factor does not accept a native-unit preference.")
                _number_in_range(updates[field], PREFERENCE_CONTROLS[bounds_key], slider=updates.get("option_key") is None)


def _action(name, parameters):
    validate_filter_parameters(name, parameters)
    return {"type": "ui_action", "action": name, "parameters": parameters}


def update_preference(factor: str, updates: dict) -> dict:
    key = factor_config(factor)["key"]
    current = get_ui_state().get("preferences", {}).get(key)
    key, patch = preference_patch(key, updates, current)
    return _action("update_preference", {"factor": key, "updates": patch})


def set_factor_importance(factor: str, importance: int) -> dict:
    return _action("set_factor_importance", {"factor": factor_config(factor)["key"], "importance": importance})


def set_hard_limit(key: str, value: float | None) -> dict:
    return _action("set_hard_limit", {"key": key, "value": value})


def get_filter_options(factor: str | None = None) -> dict:
    config = get_liveability_v3_config()
    entries = config["factors"]
    if factor is not None:
        key = factor_config(factor)["key"]
        if key not in {"housing", "population"}:
            from core.liveability_v3_service import get_liveability_v3_config as configured_config
            config = configured_config()
        entries = [factor_config(key, config)]
    return {"factors": [{key: value for key, value in entry.items()
                         if key in {"key", "label", "match_type", "options", "importance", "user_input"}}
                        for entry in entries],
            "controls": deepcopy(PREFERENCE_CONTROLS), "importance_labels": config["importance_labels"],
            "hard_limits": config["filters"]}
