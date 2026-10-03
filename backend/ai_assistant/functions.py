"""Stable interfaces; database and DS integrations intentionally remain pending.

UI builders describe actions only; they neither execute them nor persist state.
"""

if __package__:
    from .validators import (
        validate_constraints, validate_factor, validate_factors, validate_limit,
        validate_non_empty_string, validate_weights, validate_year,
    )
else:
    from validators import (
        validate_constraints, validate_factor, validate_factors, validate_limit,
        validate_non_empty_string, validate_weights, validate_year,
    )


def get_area_scores(area: str, year: int) -> dict:
    """Retrieve one SA2 area's scores for a supported data year.

    Future return: {"area": str, "sa2_code": str | None, "year": int,
    "livability_score": float | None, "factors": {factor: {"score": float | None,
    "indicators": dict}}}. Factors are housing, climate, population, green_space,
    healthcare and schools. Indicator names remain unspecified.
    """
    validate_non_empty_string(area, "area")
    validate_year(year)
    raise NotImplementedError(
        "get_area_scores requires integration with the Melbourne 2050 database."
    )


def compare_areas(areas: list[str], year: int, factors: list[str] | None = None) -> dict:
    """Compare two or more distinct SA2 areas for one year.

    Future return: {"year": int, "areas": list, "factors_used": list[str]}.
    Area entry details await the agreed database/DS contract.
    """
    if not isinstance(areas, list) or len(areas) < 2:
        raise ValueError("areas must be a list of at least two area names.")
    for area in areas:
        validate_non_empty_string(area, "area")
    if len({area.strip().casefold() for area in areas}) < 2:
        raise ValueError("areas must contain at least two distinct area names.")
    validate_year(year)
    validate_factors(factors)
    raise NotImplementedError(
        "compare_areas requires database integration and an agreed comparison output."
    )


def get_area_timeseries(area: str, factor: str | None = None) -> dict:
    """Retrieve overall or factor scores across supported projection years.

    Future return: {"area": str, "factor": str | None,
    "series": [{"year": int, "score": float | None}]}.
    """
    validate_non_empty_string(area, "area")
    validate_factor(factor)
    raise NotImplementedError(
        "get_area_timeseries requires integration with the Melbourne 2050 database."
    )


def search_areas(year: int, constraints: dict, factors: list[str] | None = None) -> dict:
    """Search SA2 areas using factor min/max bounds; filtering remains pending.

    Future return: {"year": int, "constraints": dict, "matches": list}.
    Match entry details await integration; no score range is assumed.
    """
    validate_year(year)
    validate_constraints(constraints)
    validate_factors(factors)
    raise NotImplementedError(
        "search_areas requires database integration and structured score filtering."
    )


def get_top_areas(year: int, factor: str | None = None, limit: int = 5) -> dict:
    """Retrieve top areas by overall livability or one factor; ranking is pending.

    Future return: {"year": int, "factor": str | None, "limit": int, "areas": list}.
    Ranked entry details await the agreed backend/DS contract.
    """
    validate_year(year)
    validate_factor(factor)
    validate_limit(limit)
    raise NotImplementedError(
        "get_top_areas requires database integration and backend/DS ranking logic."
    )


def get_change_rankings(
    start_year: int, end_year: int, factor: str | None = None,
    limit: int = 5, direction: str = "improvement",
) -> dict:
    """Rank score changes between two years in the requested direction.

    Future return: {"start_year": int, "end_year": int, "factor": str | None,
    "direction": str, "areas": list}. Change calculation and ordering await DS.
    """
    validate_year(start_year, "start_year")
    validate_year(end_year, "end_year")
    validate_factor(factor)
    validate_limit(limit)
    if not isinstance(direction, str) or direction not in ("improvement", "decline"):
        raise ValueError("direction must be improvement or decline.")
    raise NotImplementedError(
        "get_change_rankings requires database integration and DS change-ranking logic."
    )


def recommend_areas(
    year: int, weights: dict[str, float],
    excluded_factors: list[str] | None = None, limit: int = 5,
) -> dict:
    """Accept Gemini-interpreted priorities for ranking by backend/DS only.

    Future return: {"year": int, "weights": dict, "excluded_factors": list[str],
    "recommendations": list}. No normalisation, exclusion policy or ranking
    formula is implemented; these decisions belong to the agreed DS integration.
    """
    validate_year(year)
    validate_weights(weights)
    validate_factors(excluded_factors)
    validate_limit(limit)
    raise NotImplementedError(
        "recommend_areas requires database integration and DS recommendation logic; "
        "Gemini must not rank areas."
    )


def find_similar_areas(
    area: str, year: int, factors: list[str] | None = None, limit: int = 5,
) -> dict:
    """Find similar SA2 profiles using a future agreed DS similarity method.

    Future return: {"reference_area": str, "year": int,
    "factors": list[str] | None, "similar_areas": list}.
    No distance metric or similarity calculation is assumed.
    """
    validate_non_empty_string(area, "area")
    validate_year(year)
    validate_factors(factors)
    validate_limit(limit)
    raise NotImplementedError(
        "find_similar_areas requires database integration and DS similarity logic."
    )


def get_data_metadata(query_type: str | None = None) -> dict:
    """Retrieve verified years, factors, scope, SA2 areas and data availability.

    Future return: {"available_years": list[int], "available_factors": list[str],
    "geographic_scope": ..., "areas": list}. query_type optionally narrows the
    request; query categories and availability details await integration.
    """
    if query_type is not None:
        validate_non_empty_string(query_type, "query_type")
    raise NotImplementedError(
        "get_data_metadata requires verified project metadata and data-availability integration."
    )


def select_area(area: str | None = None, sa2_code: str | None = None) -> dict:
    """Build an area-selection request; require at least one identifier.

    Return: {"type": "ui_action", "action": "select_area",
    "parameters": {"area": str | None, "sa2_code": str | None}}.
    Identifier existence and agreement are checked by a future integration.
    """
    if area is not None:
        validate_non_empty_string(area, "area")
    if sa2_code is not None:
        validate_non_empty_string(sa2_code, "sa2_code")
    if area is None and sa2_code is None:
        raise ValueError("select_area requires area or sa2_code.")
    return {
        "type": "ui_action", "action": "select_area",
        "parameters": {"area": area, "sa2_code": sa2_code},
    }


def set_year(year: int) -> dict:
    """Build a displayed-year request without claiming data is available.

    Return: {"type": "ui_action", "action": "set_year", "parameters": {"year": int}}.
    """
    validate_year(year)
    return {"type": "ui_action", "action": "set_year", "parameters": {"year": year}}


def set_active_factors(factors: list[str]) -> dict:
    """Request replacement of the full active-factor list; [] clears it.

    Return: {"type": "ui_action", "action": "set_active_factors",
    "parameters": {"factors": list[str]}}.
    """
    if factors is None:
        raise ValueError("factors must be a list of factor names.")
    validate_factors(factors)
    return {
        "type": "ui_action", "action": "set_active_factors",
        "parameters": {"factors": list(factors)},
    }


def show_top_areas(year: int, factor: str | None = None, limit: int = 5) -> dict:
    """Request display of top areas; pair with get_top_areas for actual ranking.

    Return: {"type": "ui_action", "action": "show_top_areas",
    "parameters": {"year": int, "factor": str | None, "limit": int}}.
    This builder neither calculates rankings nor executes frontend actions.
    """
    validate_year(year)
    validate_factor(factor)
    validate_limit(limit)
    return {
        "type": "ui_action", "action": "show_top_areas",
        "parameters": {"year": year, "factor": factor, "limit": limit},
    }


def reset_view() -> dict:
    """Return {"type": "ui_action", "action": "reset_view", "parameters": {}}."""
    return {"type": "ui_action", "action": "reset_view", "parameters": {}}


def get_ui_state() -> dict:
    """Retrieve frontend/session state once a state provider has been agreed.

    Future return: {"selected_area": ..., "year": ..., "active_factors": ...,
    "previous_recommendations": ...}. Value types await the frontend contract.
    """
    raise NotImplementedError(
        "get_ui_state requires frontend/session-state integration; no state store is configured."
    )
