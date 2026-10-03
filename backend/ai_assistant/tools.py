"""Tool declarations for the existing google-genai Interactions API.

Optional nullable arguments may be omitted to use the Python defaults.
Declarations describe intended capabilities; data handlers still raise
NotImplementedError until their integrations are ready.
"""

from copy import deepcopy

if __package__:
    from .constants import SUPPORTED_FACTORS
else:
    from constants import SUPPORTED_FACTORS

AREA = {"type": "string", "description": "Greater Melbourne SA2 area name."}
YEAR = {"type": "integer", "description": "Requested data/projection year; availability requires verified metadata."}
FACTOR = {"type": "string", "enum": sorted(SUPPORTED_FACTORS)}
OPTIONAL_FACTOR = {"anyOf": [FACTOR, {"type": "null"}], "description": "Omit or use null for overall livability."}
FACTORS = {"type": "array", "items": FACTOR}
OPTIONAL_FACTORS = {"anyOf": [FACTORS, {"type": "null"}], "description": "Optional factor selection."}
LIMIT = {"type": "integer", "minimum": 1, "default": 5, "description": "Maximum number of areas to return."}
BOUNDS = {
    "type": "object",
    "properties": {"min": {"type": "number"}, "max": {"type": "number"}},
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
    "Use when the user asks about livability or factor scores for one specific "
    "Greater Melbourne SA2 area in a specific year. Explain only returned data; "
    "do not invent underlying causes or missing indicators.",
    {"area": AREA, "year": YEAR}, ["area", "year"],
)

TOOLS = [
    GET_AREA_SCORES_TOOL,
    _tool(
        "compare_areas",
        "Use when the user asks to compare two or more SA2 areas in the same year, "
        "including factor trade-offs. Compare only returned project evidence.",
        {"areas": {"type": "array", "items": AREA, "minItems": 2},
         "year": YEAR, "factors": OPTIONAL_FACTORS}, ["areas", "year"],
    ),
    _tool(
        "get_area_timeseries",
        "Use when the user asks how one area's overall or factor score changes "
        "across supported projection years, or whether its trend improves or declines.",
        {"area": AREA, "factor": OPTIONAL_FACTOR}, ["area"],
    ),
    _tool(
        "search_areas",
        "Use when the user gives explicit score thresholds to find matching SA2 areas. "
        "Pass structured factor min/max constraints; the backend performs filtering.",
        {"year": YEAR, "constraints": {
            "type": "object", "properties": {name: BOUNDS for name in sorted(SUPPORTED_FACTORS)},
            "additionalProperties": False,
        }, "factors": OPTIONAL_FACTORS}, ["year", "constraints"],
    ),
    _tool(
        "get_top_areas",
        "Use when the user asks for highest-scoring areas overall or for one factor "
        "in a year. Obtain the backend ranking; never manually invent a ranking.",
        {"year": YEAR, "factor": OPTIONAL_FACTOR, "limit": LIMIT}, ["year"],
    ),
    _tool(
        "get_change_rankings",
        "Use when the user asks which areas improve or decline most between two "
        "years. The backend/DS calculates changes and ranks areas.",
        {"start_year": YEAR, "end_year": YEAR, "factor": OPTIONAL_FACTOR,
         "limit": LIMIT, "direction": {
             "type": "string", "enum": ["improvement", "decline"], "default": "improvement",
         }}, ["start_year", "end_year"],
    ),
    _tool(
        "recommend_areas",
        "Use when the user asks where to live or describes personal priorities. "
        "Interpret preferences into non-negative relative factor weights and explicit "
        "exclusions. Backend/DS must perform numerical ranking; Gemini must not "
        "calculate, normalise or invent recommendations. Explain returned evidence only.",
        {"year": YEAR, "weights": {
            "type": "object", "properties": {
                name: {"type": "number", "minimum": 0} for name in sorted(SUPPORTED_FACTORS)
            }, "additionalProperties": False,
        }, "excluded_factors": OPTIONAL_FACTORS, "limit": LIMIT}, ["year", "weights"],
    ),
    _tool(
        "find_similar_areas",
        "Use when the user likes an area and wants alternatives with similar "
        "livability/factor profiles. Similarity must come from the backend/DS method.",
        {"area": AREA, "year": YEAR, "factors": OPTIONAL_FACTORS, "limit": LIMIT},
        ["area", "year"],
    ),
    _tool(
        "get_data_metadata",
        "Use to verify available years, factors, supported SA2 areas, geographic "
        "coverage or data availability. Do not infer availability from tool schemas.",
        {"query_type": {"anyOf": [{"type": "string"}, {"type": "null"}],
                        "description": "Optional metadata topic; omit for all metadata."}}, [],
    ),
    _tool(
        "select_area",
        "Use when the user asks to show, open, navigate to or select an SA2 area "
        "on the interface. Supply at least one of area or sa2_code. Returns a UI "
        "action request only; frontend execution is separate.",
        {"area": {"anyOf": [AREA, {"type": "null"}]},
         "sa2_code": {"anyOf": [{"type": "string"}, {"type": "null"}],
                      "description": "SA2 code as a string, if known."}}, [],
    ),
    _tool(
        "set_year",
        "Use when the user asks to change the displayed projection year. Returns "
        "a UI action request; it does not retrieve scores or prove data availability.",
        {"year": YEAR}, ["year"],
    ),
    _tool(
        "set_active_factors",
        "Use when the user asks to show, hide or restrict displayed factors. Pass "
        "the complete desired factor list; an empty list clears it. For relative "
        "changes such as hiding one factor, get_ui_state provides the existing list. "
        "Returns a UI action request only.",
        {"factors": FACTORS}, ["factors"],
    ),
    _tool(
        "show_top_areas",
        "Use when the user asks the interface to display top areas. Pair with "
        "get_top_areas to obtain the actual ranking. This returns only a display "
        "action request and does not calculate rankings or execute frontend code.",
        {"year": YEAR, "factor": OPTIONAL_FACTOR, "limit": LIMIT}, ["year"],
    ),
    _tool(
        "reset_view",
        "Use when the user asks to reset the interface or return to its default "
        "view. Returns a UI action request; frontend execution is separate.", {}, [],
    ),
    _tool(
        "get_ui_state",
        "Use when resolving references such as this area or the second recommendation, "
        "or when current selection, year or active factors are needed. State must "
        "come from frontend/session integration; never invent it.", {}, [],
    ),
]
