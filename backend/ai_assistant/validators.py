"""Validate inputs without assuming database coverage or DS formulas."""

import math

if __package__:
    from .constants import FACTOR_ALIASES, MAX_YEAR, MIN_YEAR, SUPPORTED_FACTORS, MAX_LIMIT
else:
    from constants import FACTOR_ALIASES, MAX_YEAR, MIN_YEAR, SUPPORTED_FACTORS, MAX_LIMIT


def validate_non_empty_string(value: str, name: str) -> None:
    """Require a non-blank string without modifying it."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string.")


def validate_year(year: int, name: str = "year") -> None:
    """Require an integer in the documented range; repository checks actual coverage."""
    if type(year) is not int:
        raise ValueError(f"{name} must be an integer.")
    if not MIN_YEAR <= year <= MAX_YEAR:
        raise ValueError(f"{name} must be between {MIN_YEAR} and {MAX_YEAR}.")


def validate_factor(factor: str | None) -> None:
    """Allow None for overall livability, otherwise require a canonical factor."""
    if factor is not None and (
        not isinstance(factor, str) or factor not in SUPPORTED_FACTORS | FACTOR_ALIASES.keys()
    ):
        raise ValueError(f"factor must be one of {', '.join(sorted(SUPPORTED_FACTORS))}.")


def validate_factors(factors: list[str] | None) -> None:
    """Validate an optional list; None entries are not valid factor names."""
    if factors is None:
        return
    if not isinstance(factors, list):
        raise ValueError("factors must be a list of factor names.")
    for factor in factors:
        validate_non_empty_string(factor, "factor")
        validate_factor(factor)
    if len({FACTOR_ALIASES.get(f, f) for f in factors}) != len(factors):
        raise ValueError("factors must not contain duplicate names or aliases.")


def validate_limit(limit: int) -> None:
    """Require a positive integer result limit, excluding booleans."""
    if type(limit) is not int or not 1 <= limit <= MAX_LIMIT:
        raise ValueError(f"limit must be an integer between 1 and {MAX_LIMIT}.")


def validate_ui_action(value: dict, tool_name: str | None = None) -> None:
    """Enforce the frontend action allowlist; never accept code or extra fields."""
    if __package__:
        from .filter_actions import FILTER_ACTION_SCHEMAS, validate_filter_parameters
    else:
        from filter_actions import FILTER_ACTION_SCHEMAS, validate_filter_parameters
    schemas = {
        "select_area": {"area", "sa2_code"}, "set_year": {"year"},
        "set_active_factors": {"factors"}, "show_top_areas": {"year", "factor", "limit"},
        "reset_view": set(),
        **FILTER_ACTION_SCHEMAS,
    }
    if not isinstance(value, dict) or set(value) != {"type", "action", "parameters"}:
        raise ValueError("Invalid UI action structure.")
    name, parameters = value["action"], value["parameters"]
    if (value["type"] != "ui_action" or not isinstance(name, str) or name not in schemas
            or tool_name is not None and name != tool_name
            or not isinstance(parameters, dict) or set(parameters) != schemas[name]):
        raise ValueError("Unsupported UI action or parameters.")
    if name in FILTER_ACTION_SCHEMAS:
        validate_filter_parameters(name, parameters)
        return
    if name == "select_area":
        validate_non_empty_string(parameters["area"], "area")
        code = parameters["sa2_code"]
        if not isinstance(code, str) or len(code) != 9 or not code.isascii() or not code.isdigit():
            raise ValueError("Invalid SA2 code in UI action.")
    if name in ("set_year", "show_top_areas"):
        validate_year(parameters["year"])
    if name == "set_active_factors":
        if parameters["factors"] is None:
            raise ValueError("An action requires a factor list.")
        validate_factors(parameters["factors"])
    if name == "show_top_areas":
        validate_factor(parameters["factor"])
        validate_limit(parameters["limit"])


def validate_number(value: float, name: str) -> None:
    """Require a finite JSON number, excluding booleans."""
    if type(value) not in (int, float) or (
        isinstance(value, float) and not math.isfinite(value)
    ):
        raise ValueError(f"{name} must be a finite number.")


def validate_weights(weights: dict[str, float]) -> None:
    """Validate factor priorities without normalising or imposing a formula."""
    if not isinstance(weights, dict):
        raise ValueError("weights must be a dictionary of factor names and numbers.")
    for factor, weight in weights.items():
        validate_non_empty_string(factor, "weight factor")
        validate_factor(factor)
        validate_number(weight, f"weight for {factor}")
        if weight < 0:
            raise ValueError(f"weight for {factor} must be non-negative.")
    validate_factors(list(weights))


def validate_constraints(constraints: dict) -> None:
    """Validate factor min/max bounds without filtering or assuming a score scale."""
    if not isinstance(constraints, dict):
        raise ValueError("constraints must be a dictionary.")
    for factor, bounds in constraints.items():
        validate_non_empty_string(factor, "constraint factor")
        validate_factor(factor)
        if not isinstance(bounds, dict) or not bounds or bounds.keys() - {"min", "max"}:
            raise ValueError(f"constraints for {factor} must contain min and/or max.")
        for bound, value in bounds.items():
            validate_number(value, f"{factor}.{bound}")
            if not 0 <= value <= 100:
                raise ValueError("Position constraints must be between 0 and 100.")
        if "min" in bounds and "max" in bounds and bounds["min"] > bounds["max"]:
            raise ValueError(f"minimum for {factor} must not exceed maximum.")
    validate_factors(list(constraints))
