"""Tool declarations for the existing google-genai Interactions API.

Optional nullable arguments may be omitted to use the Python defaults.
Queries execute through the existing Django connection. Iteration 3 positions are neutral, and unavailable methodology is explicit.
"""

from copy import deepcopy

if __package__:
    from .constants import FACTOR_ALIASES, MAX_YEAR, METADATA_QUERIES, MIN_YEAR, SUPPORTED_FACTORS, MAX_LIMIT, MAX_COMPARISON_AREAS, POSITION_FACTORS
else:
    from constants import FACTOR_ALIASES, MAX_YEAR, METADATA_QUERIES, MIN_YEAR, SUPPORTED_FACTORS, MAX_LIMIT, MAX_COMPARISON_AREAS, POSITION_FACTORS

AREA = {"type": "string", "description": "Greater Melbourne area name (canonical, short or partial) or SA2 code. Ambiguous matches require user clarification; never choose a candidate yourself. After selection, use its SA2 code."}
YEAR = {
    "type": "integer", "minimum": MIN_YEAR, "maximum": MAX_YEAR,
    "description": "Requested year; verify availability using metadata.",
}
FACTOR = {
    "type": "string", "enum": sorted(SUPPORTED_FACTORS | FACTOR_ALIASES.keys()),
    "description": "Canonical database factor; schools is an alias for education.",
}
PREFERENCE_FACTOR = {
    "type": "string", "enum": sorted(set(POSITION_FACTORS) | FACTOR_ALIASES.keys()),
    "description": "A supported explorer preference factor; schools means education.",
}
OPTIONAL_FACTOR = {"anyOf": [FACTOR, {"type": "null"}], "description": "Timeseries: omit for all factors. Rankings/display: a named factor is needed; omission returns an explicit unavailable result, never a universal score."}
FACTORS = {"type": "array", "items": FACTOR}
OPTIONAL_FACTORS = {"anyOf": [FACTORS, {"type": "null"}], "description": "Optional factor selection."}
LIMIT = {"type": "integer", "minimum": 1, "maximum": MAX_LIMIT, "default": 5, "description": "Maximum number of areas to return."}
BOUNDS = {
    "type": "object",
    "properties": {"min": {"type": "number", "minimum": 0, "maximum": 100}, "max": {"type": "number", "minimum": 0, "maximum": 100}},
    "minProperties": 1,
    "additionalProperties": False,
}


def _tool(name: str, description: str, properties: dict, required: list[str]) -> dict:
    """Build an independent declaration using the existing Interactions schema."""
    return {
        "type": "function", "name": name, "description": description,
        "parameters": {
            "type": "object", "properties": deepcopy(properties),
            "required": required, "additionalProperties": False,
        },
    }


GET_AREA_SCORES_TOOL = _tool(
    "get_area_scores",
    "Retrieve one SA2 area's iteration 3 positions from v_suburb_positions for a "
    "year. Positions are neutral axes: never call a high value better, or a low "
    "value worse. Read data_quality for missing factors and estimated/extrapolated "
    "flags. Only housing includes a raw value (housing_rent); no other raw "
    "indicators or causal explanations are supplied. overall_score is null.",
    {"area": AREA, "year": YEAR}, ["area", "year"],
)

TOOLS = [
    _tool(
        "update_preference",
        "Request a partial preference update in the explorer, preserving other settings. "
        "Read current preferences with get_ui_state first. Rent/budget changes are SOFT "
        "housing user_value updates in AUD/week, not hard limits. Use get_filter_options "
        "for supported options/ranges. Never invent option keys, matching rules or a numeric "
        "target for an ambiguous relative request. Changing a numeric closest target clears "
        "its old named option. The frontend must apply the request before confirming success.",
        {"factor": PREFERENCE_FACTOR, "updates": {"type": "object", "properties": {
            "match_type": {"type": "string", "enum": ["closest", "at_most"]},
            "option_key": {"anyOf": [{"type": "string"}, {"type": "null"}]},
            "target_position": {"anyOf": [{"type": "number", "minimum": 0, "maximum": 100}, {"type": "null"}]},
            "user_value": {"anyOf": [{"type": "number", "minimum": 0}, {"type": "null"}]},
        }, "additionalProperties": False}}, ["factor", "updates"],
    ),
    _tool(
        "set_factor_importance",
        "Request one factor's importance on the existing scale: 1 Very low, 2 Low, "
        "3 Moderate, 4 High, 5 Very high. Preserve all other factors. 'Not important anymore' "
        "is ambiguous: ask whether to remove the factor or lower its importance. Zero is unsupported.",
        {"factor": PREFERENCE_FACTOR, "importance": {"type": "integer", "minimum": 1, "maximum": 5}},
        ["factor", "importance"],
    ),
    _tool(
        "set_hard_limit",
        "Request one explicit must-have maximum, preserving preferences and other hard limits. "
        "Use only for explicit exclusion/only-consider/must-have requests, never for a soft preference. "
        "Supported limits are inclusive (at most), in AUD/week for rent and km for distances. "
        "Disclose inclusive semantics; clarify if strictly below is required. null removes only this limit. "
        "No custom operator or arbitrary filter source is accepted.",
        {"key": {"type": "string", "enum": ["max_weekly_rent", "max_hospital_distance", "max_beach_distance", "max_cbd_distance"]},
         "value": {"anyOf": [{"type": "number", "minimum": 0}, {"type": "null"}]}}, ["key", "value"],
    ),
    _tool("get_filter_options", "Read the explorer's supported preference options, control ranges, "
          "importance labels and hard limits. Specify factor for its database-configured named options. "
          "Do not guess a target for 'more' if multiple settings would fit; ask a brief clarification.",
          {"factor": {"anyOf": [PREFERENCE_FACTOR, {"type": "null"}],
                      "description": "Specify a factor for its configured options; omit for the general settings contract."}}, []),
    GET_AREA_SCORES_TOOL,
    _tool(
        "compare_areas",
        "Use to compare two or more SA2 profiles in the same year. Report positions and "
        "units; do not infer which area is better without explicit preferences and "
        "methodology. Missing data must remain unavailable.",
        {"areas": {"type": "array", "items": AREA, "minItems": 2, "maxItems": MAX_COMPARISON_AREAS},
         "year": YEAR, "factors": OPTIONAL_FACTORS}, ["areas", "year"],
    ),
    _tool(
        "get_area_timeseries",
        "Use for chronological factor positions and native measurements across "
        "supported years. factor=None returns all factor evidence and unavailable "
        "overall scores. Per-year percentile changes are relative ranks, not absolute "
        "improvement.",
        {"area": AREA, "factor": OPTIONAL_FACTOR}, ["area"],
    ),
    _tool(
        "search_areas",
        "Find areas satisfying inclusive min/max thresholds on neutral 0-to-100 positions. "
        "For qualitative 'strong'/'high' factor searches without numeric bounds, use min=70 "
        "for each named factor and disclose this search assumption, not a quality rating. "
        "Explicit user bounds take precedence. Combine all constraints in ONE call and "
        "pass the named factor keys in factors to avoid filtering on unrelated missing data. "
        "Use an explicit year directly; the backend checks coverage. No preparatory "
        "metadata or UI-state call is needed when year/factors are supplied. "
        "Explain the returned matches once; empty matches do not justify relaxing bounds. "
        "Do not translate a native-unit rent budget into a percentile. Areas missing "
        "any selected or constrained factor are excluded.",
        {"year": YEAR, "constraints": {
            "type": "object", "properties": {name: BOUNDS for name in sorted(SUPPORTED_FACTORS | FACTOR_ALIASES.keys())},
            "additionalProperties": False,
        }, "factors": OPTIONAL_FACTORS}, ["year", "constraints"],
    ),
    _tool(
        "get_top_areas",
        "Use only when the user explicitly asks for the highest axis positions of a "
        "named factor. This is descriptive descending-position order, not best places "
        "to live. Overall best-area requests return methodology_unavailable; never "
        "replace them with a neutral-axis ranking.",
        {"year": YEAR, "factor": OPTIONAL_FACTOR, "limit": LIMIT}, ["year"],
    ),
    _tool(
        "get_change_rankings",
        "Use increase/decrease to rank numerical position changes for a named factor "
        "between two years. Legacy improvement/decline alias numerical increase/decrease "
        "only, never objectively better/worse. Do not call "
        "percentile changes native-unit changes.",
        {"start_year": YEAR, "end_year": YEAR, "factor": OPTIONAL_FACTOR,
         "limit": LIMIT, "direction": {
             "type": "string", "enum": ["improvement", "decline", "increase", "decrease"], "default": "improvement",
         }}, ["start_year", "end_year"],
    ),
    _tool(
        "recommend_areas",
        "Rank using the approved frontend weighted-position calculation. Active priorities "
        "must be 1 to 5 (50/30/20 priorities can be expressed as 5/3/2). Excluded factors "
        "do not contribute; incomplete candidates are excluded. This user-weighted score "
        "is not universal livability. Backend computes and rounds scores; never calculate them yourself.",
        {"year": YEAR, "weights": {
            "type": "object", "properties": {
                name: {"type": "number", "minimum": 1, "maximum": 5} for name in sorted(SUPPORTED_FACTORS | FACTOR_ALIASES.keys())
            }, "additionalProperties": False,
        }, "excluded_factors": OPTIONAL_FACTORS, "limit": LIMIT}, ["year", "weights"],
    ),
    _tool(
        "find_similar_areas",
        "Find similar areas by backend-computed Euclidean distance on the chosen 0..100 "
        "positions. Lower distance means more similar, not better. Excludes the reference "
        "and incomplete candidates; use the returned distance and quality flags.",
        {"area": AREA, "year": YEAR, "factors": OPTIONAL_FACTORS, "limit": LIMIT},
        ["area", "year"],
    ),
    _tool(
        "get_data_metadata",
        "Use to verify actual timeline years, factor configuration, scope, supported "
        "SA2 names/codes, availability or preference options. position_factors lists "
        "active keys exposed by the view; schools maps to education. Metadata is not proof that every "
        "factor has data in every year.",
        {"query_type": {"anyOf": [{"type": "string", "enum": sorted(METADATA_QUERIES)}, {"type": "null"}],
                        "description": "Metadata section: " + ", ".join(sorted(METADATA_QUERIES)) + ". Omit for all metadata."}}, [],
    ),
    _tool(
        "select_area",
        "Use when the user asks to show, open, navigate to or select an SA2 area on the "
        "interface. Supply at least one of area or sa2_code. Resolves identity first; "
        "ambiguous input returns candidates for user clarification, not an action. "
        "A successful UI action contains canonical name and code; frontend execution is separate.",
        {"area": {"anyOf": [AREA, {"type": "null"}]},
         "sa2_code": {"anyOf": [{"type": "string"}, {"type": "null"}],
                      "description": "SA2 code as a string, if known."}}, [],
    ),
    _tool(
        "set_year",
        "Use when the user asks to change the displayed projection year. Returns a UI "
        "action request after checking the actual timeline years.",
        {"year": YEAR}, ["year"],
    ),
    _tool(
        "set_active_factors",
        "Use when the user asks to show, hide or restrict displayed factors. Pass the "
        "complete desired factor list; duplicates are removed and an empty list clears it. For relative changes "
        "such as hiding one factor, get_ui_state provides the existing list. Returns a "
        "UI action request only.",
        {"factors": FACTORS}, ["factors"],
    ),
    _tool(
        "show_top_areas",
        "Use for requests to open/show the Top Recommended Areas section in the application, "
        "or display top areas. This is the supported UI action for that section. "
        "Its ranking data is neutral factor positions, not personalised scores or ranks. "
        "Retrieve the highest numeric positions using get_top_areas and request their "
        "display. Returns ranking data and an allowlisted action. Read get_ui_state for "
        "an omitted year/factor; a single active factor can supply the factor. Ask for "
        "missing or ambiguous arguments rather than claiming no interface access. A factor is needed; "
        "there is no implicit overall ranking or frontend code execution.",
        {"year": YEAR, "factor": OPTIONAL_FACTOR, "limit": LIMIT}, ["year"],
    ),
    _tool(
        "reset_view",
        "Use when the user asks to reset the interface or return to its default view. "
        "Returns a UI action request; frontend execution is separate.", {}, [],
    ),
    _tool(
        "get_ui_state",
        "Use when resolving references such as this area or the second recommendation, "
        "or when current selection, year or active factors are needed. State must come "
        "from frontend/session integration; never invent it.", {}, [],
    ),
]

