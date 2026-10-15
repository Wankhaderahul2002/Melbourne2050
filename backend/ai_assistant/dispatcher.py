"""Explicit allowlist for Gemini tool execution; no arbitrary code dispatch."""

from collections.abc import Callable
from inspect import signature

if __package__:
    from . import functions
    from . import filter_actions
    from .data_service import AreaResolutionError
else:
    import functions
    import filter_actions
    from data_service import AreaResolutionError

FUNCTION_HANDLERS: dict[str, Callable[..., dict]] = {
    "update_preference": filter_actions.update_preference,
    "set_factor_importance": filter_actions.set_factor_importance,
    "set_hard_limit": filter_actions.set_hard_limit,
    "get_filter_options": filter_actions.get_filter_options,
    "get_area_scores": functions.get_area_scores,
    "compare_areas": functions.compare_areas,
    "get_area_timeseries": functions.get_area_timeseries,
    "search_areas": functions.search_areas,
    "get_top_areas": functions.get_top_areas,
    "get_change_rankings": functions.get_change_rankings,
    "recommend_areas": functions.recommend_areas,
    "find_similar_areas": functions.find_similar_areas,
    "get_data_metadata": functions.get_data_metadata,
    "select_area": functions.select_area,
    "set_year": functions.set_year,
    "set_active_factors": functions.set_active_factors,
    "show_top_areas": functions.show_top_areas,
    "reset_view": functions.reset_view,
    "get_ui_state": functions.get_ui_state,
}


def execute_function(name: str, arguments: dict) -> dict:
    """Check call shape and dispatch; preserve handler validation/integration errors."""
    if not isinstance(name, str) or name not in FUNCTION_HANDLERS:
        raise ValueError(f"Unknown function requested: {name!r}")
    if not isinstance(arguments, dict) or any(not isinstance(key, str) for key in arguments):
        raise ValueError("Function arguments must be a dictionary with string keys.")
    handler = FUNCTION_HANDLERS[name]
    try:
        signature(handler).bind(**arguments)
    except TypeError as exc:
        raise ValueError(f"Invalid arguments for {name}: {exc}") from exc
    try:
        return handler(**arguments)
    except AreaResolutionError as exc:
        return exc.result
