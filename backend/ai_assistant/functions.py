"""Validated iteration 3 tools using the existing read-only Django repository.

UI builders describe actions only. Positions are neutral, not higher-is-better
scores. Recommendations use the active frontend formula; similarity is Euclidean.
"""

if __package__:
    from .data_service import DataService, area_scores_from_view, canonical, require_area, validate_supported_year, active_position_factors
    from .constants import METADATA_QUERIES, MAX_COMPARISON_AREAS
    from .validators import (
        validate_constraints, validate_factor, validate_factors, validate_limit,
        validate_non_empty_string, validate_weights, validate_year,
    )
else:
    from data_service import DataService, area_scores_from_view, canonical, require_area, validate_supported_year, active_position_factors
    from constants import METADATA_QUERIES, MAX_COMPARISON_AREAS
    from validators import (
        validate_constraints, validate_factor, validate_factors, validate_limit,
        validate_non_empty_string, validate_weights, validate_year,
    )


def get_area_scores(area: str, year: int) -> dict:
    """Read one resolved SA2/year from the verified v_suburb_positions view.

    Return: {area, short_name, sa2_code, year, overall_score: None, location:
    {lga_name, region, centroid_lat, centroid_lon}, factors: {code: {position}},
    data_quality: {factors_available, factors_missing, any_extrapolated,
    any_estimated}, value_semantics}. Housing additionally exposes raw_value
    from housing_rent. Null positions stay null; zero remains a valid position.
    Resolution prefers SA2 code, then canonical full name, then an unambiguous
    short name. No universal score or unexposed raw indicators are calculated.
    """
    validate_non_empty_string(area, "area")
    validate_year(year)
    return area_scores_from_view(area, year)


def compare_areas(areas: list[str], year: int, factors: list[str] | None = None) -> dict:
    """Compare distinct SA2 profiles without declaring a neutral axis better.

    Return: {year, areas: [get_area_scores-shaped profiles], factors_used,
    value_semantics}. Optional factors limit the comparison, with schools mapped
    to education. All identifiers must resolve to distinct supported areas.
    """
    if not isinstance(areas, list) or not 2 <= len(areas) <= MAX_COMPARISON_AREAS:
        raise ValueError("areas must contain between 2 and 20 area names or SA2 codes.")
    for area in areas:
        validate_non_empty_string(area, "area")
    if len({area.strip().casefold() for area in areas}) < 2:
        raise ValueError("areas must contain at least two distinct area names.")
    validate_year(year)
    validate_factors(factors)
    return DataService().compare(areas, year, factors)


def get_area_timeseries(area: str, factor: str | None = None) -> dict:
    """Retrieve chronological observations for every stored timeline year.

    Return: {area, sa2_code, factor, series: [{year, score: None, is_projection,
    position, availability, ...factor detail}], value_semantics, reason}.
    When factor is None, each entry instead includes all factors and the explicit
    unavailable overall-score status. Missing rows remain not_recorded, never zero.
    """
    validate_non_empty_string(area, "area")
    validate_factor(factor)
    return DataService().timeseries(area, factor)


def search_areas(year: int, constraints: dict, factors: list[str] | None = None) -> dict:
    """Filter neutral positions by inclusive factor min/max bounds (0 to 100).

    Return: {year, constraints, matches: [profiles], factors_used,
    value_semantics, excluded_incomplete_count}. Every selected/constrained factor
    must be available. Constraints are positions, never rent/native-unit budgets.
    """
    validate_year(year)
    validate_constraints(constraints)
    validate_factors(factors)
    return DataService().search(year, constraints, factors)


def get_top_areas(year: int, factor: str | None = None, limit: int = 5) -> dict:
    """Order a named factor's highest axis positions; this is not a best-area ranking.

    Return: {year, factor, limit, areas: [profiles], ranking_basis,
    value_semantics, is_preference_ranking: False, warning, excluded_incomplete_count}.
    Ties use SA2 code for stable display. factor=None returns areas=[] with
    status=methodology_unavailable and a reason; no overall score is invented.
    """
    validate_year(year)
    validate_factor(factor)
    validate_limit(limit)
    return DataService().top(year, factor, limit)


def get_change_rankings(
    start_year: int, end_year: int, factor: str | None = None,
    limit: int = 5, direction: str = "improvement",
) -> dict:
    """Rank numerical position increases/decreases between two ordered years.

    Return: {start_year, end_year, factor, direction, areas: [{area, sa2_code,
    start_position, end_position, position_change, start, end}], value_semantics,
    excluded_incomplete_count, warning}. Areas missing either endpoint are excluded.
    improvement/decline alias numeric increase/decrease. factor=None returns
    methodology_unavailable; no universal improvement is inferred.
    """
    validate_year(start_year, "start_year")
    validate_year(end_year, "end_year")
    validate_factor(factor)
    validate_limit(limit)
    if start_year >= end_year:
        raise ValueError("start_year must be earlier than end_year.")
    if not isinstance(direction, str) or direction not in ("improvement", "decline", "increase", "decrease"):
        raise ValueError("direction must be improvement, decline, increase or decrease.")
    return DataService().changes(start_year, end_year, factor, limit, direction)


def recommend_areas(
    year: int, weights: dict[str, float],
    excluded_factors: list[str] | None = None, limit: int = 5,
) -> dict:
    """Rank areas using the active frontend weighted-position formula (priorities 1..5).

    Return weights_used, effective_weights, recommendations and methodology.
    Exclusions do not contribute; incomplete candidates are excluded. Rounding
    matches frontend Math.round. This is not a universal livability score.
    """
    validate_year(year)
    validate_weights(weights)
    validate_factors(excluded_factors)
    validate_limit(limit)
    excluded = {canonical(factor) for factor in (excluded_factors or [])}
    if not any(value > 0 and canonical(key) not in excluded for key, value in weights.items()):
        raise ValueError("At least one non-excluded factor must have positive weight.")
    return DataService().recommend(year, weights, excluded_factors or [], limit)


def find_similar_areas(
    area: str, year: int, factors: list[str] | None = None, limit: int = 5,
) -> dict:
    """Rank candidates by Euclidean distance over selected 0..100 positions.

    Exclude the reference and incomplete candidates. Lower distance means more
    similar, not better. Return factors_used, distances, quality and methodology.
    """
    validate_non_empty_string(area, "area")
    validate_year(year)
    validate_factors(factors)
    validate_limit(limit)
    return DataService().similar(area, year, factors, limit)


def get_data_metadata(query_type: str | None = None) -> dict:
    """Read verified timeline, factor, geographic and preference configuration.

    Return all metadata or the selected section: available_years/timeline,
    available_factors/factor_definitions/factor_aliases, geographic_scope,
    areas, data_availability, preference_config. No row counts or default
    choices are fabricated. position_factors lists active factors exposed by the
    verified view, separately from legacy metadata such as climate.
    """
    if query_type is not None:
        validate_non_empty_string(query_type, "query_type")
        if query_type not in METADATA_QUERIES:
            raise ValueError(f"query_type must be one of {', '.join(sorted(METADATA_QUERIES))}.")
    return DataService().metadata(query_type)


def select_area(area: str | None = None, sa2_code: str | None = None) -> dict:
    """Build an area-selection request; require at least one identifier.

    Return: {"type": "ui_action", "action": "select_area",
    "parameters": {"area": str | None, "sa2_code": str | None}}.
    Resolve identity before building an action; ambiguous input requests clarification.
    """
    if area is not None:
        validate_non_empty_string(area, "area")
    if sa2_code is not None:
        validate_non_empty_string(sa2_code, "sa2_code")
    if area is None and sa2_code is None:
        raise ValueError("select_area requires area or sa2_code.")
    resolved = require_area(sa2_code if sa2_code is not None else area)
    if sa2_code is not None and resolved["sa2_code"] != sa2_code.strip():
        raise ValueError("sa2_code must be an exact supported SA2 code.")
    if area is not None and sa2_code is not None:
        named = require_area(area)
        if named["sa2_code"] != resolved["sa2_code"]:
            raise ValueError("area and sa2_code identify different SA2 areas.")
    return {
        "type": "ui_action", "action": "select_area",
        "parameters": {"area": resolved["area"], "sa2_code": resolved["sa2_code"]},
    }


def set_year(year: int) -> dict:
    """Build a displayed-year request after validating timeline_year.

    Return: {"type": "ui_action", "action": "set_year", "parameters": {"year": int}}.
    """
    validate_supported_year(year)
    return {"type": "ui_action", "action": "set_year", "parameters": {"year": year}}


def set_active_factors(factors: list[str]) -> dict:
    """Request replacement of the full active-factor list; [] clears it.

    Return: {"type": "ui_action", "action": "set_active_factors",
    "parameters": {"factors": list[str]}}.
    """
    if factors is None:
        raise ValueError("factors must be a list of factor names.")
    if not isinstance(factors, list):
        raise ValueError("factors must be a list.")
    for factor in factors:
        validate_non_empty_string(factor, "factor")
        validate_factor(factor)
    selected = list(dict.fromkeys(canonical(factor) for factor in factors))
    if selected and set(selected) - set(active_position_factors()):
        raise ValueError("One or more factors are not active in the database's Iteration 3 positions.")
    return {
        "type": "ui_action", "action": "set_active_factors",
        "parameters": {"factors": selected},
    }


def show_top_areas(year: int, factor: str | None = None, limit: int = 5) -> dict:
    """Calculate and request display of the highest numeric factor positions.

    Return {data: ranking, actions: [action]}; factor=None returns no action.
    Delegates calculation to get_top_areas and never executes frontend actions.
    """
    ranking = get_top_areas(year, factor, limit)
    action = {"type": "ui_action", "action": "show_top_areas",
              "parameters": {"year": year, "factor": canonical(factor) if factor else None, "limit": limit}}
    return {"data": ranking, "actions": [] if ranking.get("status") == "methodology_unavailable" else [action]}



def reset_view() -> dict:
    """Request reset; chat context clears selection/factors and awaits reported year."""
    return {"type": "ui_action", "action": "reset_view", "parameters": {}}


def get_ui_state() -> dict:
    """Return request-scoped reported UI state and pending actions; never invent state.

    Return: {selected_area, sa2_code, year, active_factors, state_source,
    previous_recommendations, pending_actions}. Unknown values are null.
    Without chat context, unknown fields stay null. No global state is invented.
    """
    if __package__:
        from .context import get_ui_state as read_state
    else:
        from context import get_ui_state as read_state
    return read_state()
