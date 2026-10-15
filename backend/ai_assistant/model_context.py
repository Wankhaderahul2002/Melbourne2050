"""Select existing tools and project their results for the model, without I/O."""

from copy import deepcopy
import re

from .tools import TOOLS


def _matches(pattern: str, message: str) -> bool:
    return re.search(pattern, message, re.IGNORECASE) is not None


def wants_methodology(message: str) -> bool:
    """Opt in to detailed evidence for explicit method/source questions, not 'why'."""
    if _matches(r"\b(no|without|skip|omit|hide|exclude|don't|do not)\b.{0,35}\b(methodolog\w*|rationale|formulas?|technical detail\w*)\b", message):
        return False
    return _matches(
        r"\b(methodolog\w*|methods?|rationale|formula\w*|calculat\w*|algorithm\w*|"
        r"data source\w*|sources|provenance|baseline\w*|normalis\w*|normaliz\w*)\b|"
        r"\bhow\b.*\b(work|works|computed|derived|generated|projected|forecast\w*|modelled|modeled|ranked|scored)\b|"
        r"\bwhere\b.*\b(data|numbers|values)\b.*\b(from|come)\b",
        message,
    )


_CHANGE_VIEW = r"\bchange (the |my |active )?(year|factors|view|selection)\b|\bchange (it|this) to 20\d{2}\b"
_UI_COMMAND = r"(?:show|display|open|select|navigate|switch|set|hide|reset|clear|enable|disable|take me|go to|go back)"
_TOP_SECTION_NAVIGATION = (
    r"\b(?:show|display|open|navigate(?:\s+to)?|go\s+to|take\s+me\s+to)\s+"
    r"(?:me\s+)?(?:the\s+)?top\s+recommended\s+areas\b"
)


def _ui_tool_names(message: str, *, top: bool) -> set[str]:
    """Route UI commands by their targets; keep compound actions independent."""
    names = set()
    factor_name = r"(?:factors?|housing|healthcare|transport|population|education|schools?|green[ _]space|climate|environment)"
    factor_list = rf"{factor_name}(?:(?:\s*,\s*(?:and\s+)?|\s+(?:and|&)\s+){factor_name})*"
    polite = r"(?:please\s+)?(?:(?:can|could|would)\s+you\s+)?(?:please\s+)?"
    # Split only before another command, not between names in a factor list.
    clauses = re.split(rf";|\b(?:and|then)\s+(?={polite}(?:{_UI_COMMAND}|use|change|restrict|limit)\b)", message, flags=re.IGNORECASE)
    for clause in clauses:
        # 'Show me how ...' asks for an explanation, not a map action.
        ui_message = re.sub(r"\bshow (?:me )?(?:how|why|what|whether|if)\b", "", clause, flags=re.IGNORECASE)
        if _matches(
            rf"^\s*{polite}(?:show|display|list|read|get)\s+(?:me\s+)?(?:(?:the|my)\s+)?"
            r"(?:(?:current|active|selected)\s+)+(?:ui\s+)?(?:state|settings|view|map|factors?|year|area|selection)[.!?\s]*$",
            ui_message,
        ):
            names.add("get_ui_state")
            continue
        use_factors = _matches(
            rf"^\s*{polite}(?:only\s+)?use\s+(?:only\s+)?{factor_list}(?:\s+factors?)?"
            r"(?:\s+(?:on|in)\s+(?:the\s+)?(?:map|view|application))?[.!?\s]*$", ui_message,
        )
        restrict_factors = _matches(r"\b(?:restrict|limit)\s+(?:(?:the|my|active|displayed)\s+)*factors?\b", ui_message)
        if not (use_factors or restrict_factors or _matches(_CHANGE_VIEW, ui_message)
                or _matches(rf"\b{_UI_COMMAND}\b|\bdefault view\b", ui_message)):
            continue
        if _matches(r"\b(reset|default view)\b|\bclear (the )?(map|view|everything)\b", ui_message):
            names.add("reset_view")
            continue
        if _matches(_TOP_SECTION_NAVIGATION, ui_message) or (top and _matches(r"\b(top|highest|rankings?|ranked|best)\b", ui_message)):
            names.add("show_top_areas")
            continue
        if _matches(r"\b20\d{2}\b|\byear\b", ui_message):
            names.add("set_year")
        if _matches(rf"\b{factor_name}\b", ui_message):
            names.add("set_active_factors")
        # A year/factor command does not identify an area, even on the map.
        controls_only = use_factors or restrict_factors or _matches(
            rf"^\s*{polite}show (?:me )?(?:only )?(?:(?:the year )?20\d{{2}}|{factor_list})[.!?\s]*$",
            ui_message,
        )
        if not controls_only and _matches(r"\b(open|select|navigate|take me|go to)\b|\bshow me\b|\bon (the )?map\b", ui_message):
            names.add("select_area")
    return names


def filter_tool_names(message: str) -> set[str]:
    """Preference edits take priority over historical change and area-search wording."""
    factor = r"\b(rent|budget|housing|population|green[ _]space|schools?|education|healthcare|hospital|transport|environment|beach|cbd|factors?)\b"
    if not _matches(factor, message):
        return set()
    names = set()
    hard = _matches(r"\b(only consider|must[- ]have|hard (?:limits?|filters?)|exclude areas|strict(?:ly)?|no areas)\b|"
                    r"\bremove\b.*\blimit\b", message)
    importance = _matches(r"\b(importance|important|priorit(?:y|ies))\b", message)
    edit = _matches(r"\b(change|set|update|prefer|increase|decrease|raise|lower|adjust|make|remove|add|drop|stop|exclude|include)\b", message)
    if hard:
        names.add("set_hard_limit")
    elif importance and (edit or _matches(r"\b(no longer|not|anymore)\b", message)):
        names.add("set_factor_importance")
        if _matches(r"\b(no longer|not|anymore)\b", message):
            names.add("set_active_factors")
    elif edit:
        if _matches(r"\b(remove|add|drop|exclude|include)\b", message):
            names.add("set_active_factors")
        elif _matches(r"\b(rent|budget|prefer|target|distance|density|green[ _]space|schools?|education|healthcare|transport|environment|beach)\b", message):
            names.add("update_preference")
    # Explanatory/history questions must retain their data tools.
    if _matches(r"^\s*(how|why|what|which|has|did)\b", message):
        return set()
    return names | {"get_ui_state", "get_filter_options"} if names else set()


def wants_personalised_result(message: str) -> bool:
    """Identify questions whose score/rank must come from frontend results."""
    return _matches(
        r"\b(personalis\w*|recommend\w*|top\s*5|rank(?:ed|ing)?|factor match\w*|"
        r"liveability score|livability score|preferences?|priorit\w*|importance|"
        r"important|matters?|care)\b|"
        r"\bwhere\b.{0,40}\b(live|move)\b|"
        r"\b(?:good (?:fit|match)(?: for me)?|match for me|my (?:score|results?|matches?))\b",
        message,
    )


def select_tools(message: str, state: dict, *, resume: bool = False) -> list[dict]:
    """Cheap, conservative intent routing; the model still chooses calls/arguments.

    Keep the existing schemas intact. Remember the last selection for short
    follow-ups and explicit SA2 clarification; never reload all tools by default.
    """
    previous = set(state.get("model_tool_context", {}).get("tools", []))
    filters = filter_tool_names(message)
    if filters and not resume:
        return [tool for tool in TOOLS if tool["name"] in filters]
    # Iteration 3 personalised results are calculated by the frontend application.
    # They are supplied as trusted context, never regenerated by a chat tool.
    previous.discard("recommend_areas")
    # Navigating to a named section does not request a personalised calculation.
    personalised = wants_personalised_result(
        re.sub(_TOP_SECTION_NAVIGATION, "", message, flags=re.IGNORECASE)
    )
    if _matches(r"^\s*(hi|hello|hey|thanks|thank you|bye)[!. ]*$", message):
        return []
    names = set()
    if _matches(r"\b(compar\w*|versus|vs|trade[ -]?offs?)\b|\b(difference|better)\b.*\b(between|than)\b", message):
        names.add("compare_areas")
    if _matches(r"\b(similar\w*|alternatives?)\b|\b(areas?|suburbs?|places?) like\b", message):
        names.add("find_similar_areas")
    change_view = _matches(_CHANGE_VIEW, message)
    trend = not change_view and _matches(r"\b(trends?|timeseries|over time|over the years|changed?|changes|increas\w*|decreas\w*|improv\w*|declin\w*)\b|"
                     r"\b(getting|got) (better|worse)\b|\b20\d{2}\s*(?:to|[-–])\s*20\d{2}\b", message)
    if trend:
        rankings = _matches(r"\b(which areas?|which suburbs?|most|least|largest|biggest|rank\w*|top)\b", message)
        names.add("get_change_rankings" if rankings else "get_area_timeseries")
    top = _matches(r"\b(top|highest|rankings?|ranked|best)\b", message) and not trend and not personalised
    if top:
        names.add("get_top_areas")
    if _matches(r"\b(above|below|at least|at most|thresholds?|minimum|maximum|between \d+|higher than|lower than)\b|[<>]=?\s*\d|"
                r"\b(find|search|filter)\b.*\b(constraints?|conditions?|requirements?)\b|"
                r"\b(find|search|filter)\b.*\b(areas?|suburbs?|places?)\b.*\b(strong|high)\b", message):
        names.add("search_areas")

    ui_tools = _ui_tool_names(message, top=top)
    names.update(ui_tools)
    if "show_top_areas" in ui_tools:
        names.discard("get_top_areas")

    metadata = (not personalised and wants_methodology(message)) or _matches(
        r"\b(metadata|coverage|geographic|supported|available|definitions?|meaning|semantics)\b|"
        r"\bwhat\b.*\b(years|factors|areas|options)\b.*\b(support|cover|include)\b", message)
    if personalised:
        metadata = False
    if metadata:
        names.add("get_data_metadata")
    contextual = _matches(r"\b(this|that|these|those|it|them|selected|current|active|first|second|third)\b|\bwhat about\b", message)
    if contextual and not personalised:
        names.add("get_ui_state")

    if not personalised and not metadata and not names - {"select_area", "set_year", "set_active_factors", "get_ui_state"} and _matches(
        r"\b(scores?|positions?|profile|livability|liveability|rent|distance)\b|\b(tell me about|how is|explain)\b", message
    ):
        names.add("get_area_scores")

    if personalised:
        # Personalised explanations use validated frontend results. Retain only
        # explicit interface requests; never offer a factual tool as a substitute
        # scoring/ranking source.
        names.intersection_update({
            "select_area", "set_year", "set_active_factors", "reset_view",
        } | ({"show_top_areas"} if "show_top_areas" in ui_tools else set()))

    # A new explicit task replaces the previous one; a short continuation reuses it.
    operations = names - {"get_ui_state", "get_data_metadata"}
    if resume or (not personalised and not operations and previous and (
        not names or contextual or wants_methodology(message)
        or _matches(r"^\s*(?:20\d{2}|\d{9})[?.! ]*$", message)
    )):
        names.update(previous)
    names.discard("recommend_areas")
    if not names and not personalised:
        names.add("get_area_scores")
    elif (not personalised and names == {"get_ui_state"}
          and not _matches(r"\b(selected|current|active|view|map|showing)\b", message)):
        names.add("get_area_scores")

    # Data calls may need years/definitions; UI state resolves references and
    # relative actions without guessing an area, year or active-factor list.
    # Search validates its own year/factors and returns interpretation evidence.
    # An explicit year and no contextual references need no preparatory calls.
    self_contained_search = names == {"search_areas"} and _matches(r"\b20\d{2}\b", message) and not contextual
    if names - {"reset_view", "get_ui_state"} and not self_contained_search:
        names.add("get_data_metadata")
        names.add("get_ui_state")
    return [tool for tool in TOOLS if tool["name"] in names]


_DETAIL_KEYS = {"rationale", "methodology", "metadata", "description", "notes", "source",
                "metric_id", "factor_id", "method_id", "display_order", "home_label"}
_PROFILE_KEYS = {"area", "sa2_code", "year", "overall_score", "status", "factors", "data_quality",
                 "is_projection", "recommendation_score", "match_score", "rank", "km_from_cbd", "distance",
                 "value_semantics", "warning", "reason"}
_FACTOR_KEYS = {"position", "raw_value", "unit", "availability", "quality_flag", "is_extrapolated",
                "position_meaning", "baseline_mode"}


def compact_result(name: str, result: dict, *, include_methodology: bool = False,
                   message: str = "", arguments: dict | None = None) -> dict:
    """Create LLM-only evidence; never mutate public data, actions or session state.

    Values, nulls, zeroes, quality, errors and all ambiguity candidates survive.
    Methodology opt-in retains the full already-sanitised public evidence.
    """
    if name == "get_filter_options" or include_methodology or "error" in result or result.get("status") in {"ambiguous", "not_found"}:
        # This helper already returns a small settings contract. In particular,
        # controls.position is a slider definition, not an area factor profile.
        return deepcopy(result)
    location_requested = _matches(r"\b(location|where|region|lga|council|coordinates?|latitude|longitude)\b", message)

    def compact(value):
        if isinstance(value, list):
            return [compact(item) for item in value]
        if not isinstance(value, dict):
            return value
        fields = value
        if "area" in value and isinstance(value.get("factors"), dict):
            keys = _PROFILE_KEYS | ({"location", "short_name"} if location_requested else set())
            fields = {key: item for key, item in value.items() if key in keys}
        elif "position" in value and "year" not in value and "factors" not in value:
            fields = {key: item for key, item in value.items() if key in _FACTOR_KEYS}
        projected = {key: compact(item) for key, item in fields.items()
                     if key not in _DETAIL_KEYS and key != "stored_raw_value"}
        # Keep short interpretation facts even when omitting a long methodology.
        method = value.get("methodology")
        if isinstance(method, dict):
            for key in ("metric", "lower_distance_means", "semantics"):
                if key in method:
                    projected.setdefault(key, method[key])
        return projected

    projected = compact(result)
    if name == "get_area_timeseries" and result.get("factor") is not None:
        # Single-factor series already expose the same observation at each row's top level.
        for row in projected.get("series", []):
            if "position" in row:
                row.pop("factors", None)
    if name == "recommend_areas":
        projected.pop("weights", None)  # weights_used already excludes omitted factors.
    if name == "get_data_metadata" and not (arguments or {}).get("query_type"):
        # Omitted query_type returns every metadata section, including the entire
        # SA2 catalogue. Send just the section(s) needed for this question.
        keep = {"available_years", "available_factors", "position_factors", "factor_aliases", "geographic_scope"}
        if _matches(r"\b(factors?|meaning|definitions?|semantics|positions?)\b", message):
            keep.update({"factor_definitions", "position_semantics"})
        if _matches(r"\b(list|names?|codes?)\b.*\b(areas?|suburbs?|sa2)\b|\bwhich (areas?|suburbs?)\b", message):
            keep.add("areas")
        if _matches(r"\b(availability|missing|coverage)\b", message):
            keep.add("data_availability")
        if _matches(r"\b(preferences?|options?|defaults?)\b", message):
            keep.add("preference_config")
        projected = {key: value for key, value in projected.items() if key in keep}
    return projected
