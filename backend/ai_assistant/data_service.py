"""Iteration 3 query orchestration and JSON-safe transformations, without I/O.

Positions are neutral axes. No overall score, preference matching formula or
similarity formula is defined by the supplied reference, so none is invented here.
"""

from decimal import Decimal
import math

if __package__:
    from .constants import FACTOR_ALIASES, MAX_YEAR, METADATA_QUERIES, MIN_YEAR, SUPPORTED_FACTORS
    from .repository import DataIntegrityError, Repository
    from .validators import validate_non_empty_string
else:
    from constants import FACTOR_ALIASES, MAX_YEAR, METADATA_QUERIES, MIN_YEAR, SUPPORTED_FACTORS
    from repository import DataIntegrityError, Repository
    from validators import validate_non_empty_string


OVERALL_REASON = (
    "Iteration 3 has no stored overall livability score. Factor choices and an "
    "agreed preference-match/aggregation method are required; neutral positions "
    "must not be averaged or treated as higher-is-better scores."
)


def canonical(factor: str) -> str:
    return FACTOR_ALIASES.get(factor, factor)


def number(value: object, field: str, nullable: bool = True) -> float | None:
    """Convert MySQL Decimal values to finite JSON numbers without replacing nulls."""
    if value is None and nullable:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise DataIntegrityError(f"Invalid numeric {field} in project data.")
    try:
        result = float(value)
    except (OverflowError, ValueError):
        raise DataIntegrityError(f"Invalid numeric {field} in project data.") from None
    if not math.isfinite(result):
        raise DataIntegrityError(f"Non-finite {field} in project data.")
    return result


def boolean(value: object, field: str) -> bool:
    if type(value) not in (int, bool) or value not in (0, 1):
        raise DataIntegrityError(f"Invalid boolean {field} in project data.")
    return bool(value)


def require(row: dict, keys: tuple[str, ...]) -> None:
    if any(key not in row for key in keys):
        raise DataIntegrityError("A repository row is missing required columns.")


def unavailable(collection: str, reason: str = OVERALL_REASON, **fields: object) -> dict:
    return {**fields, "status": "methodology_unavailable", "reason": reason, collection: []}


class AreaResolutionError(ValueError):
    """Expected conversation outcome, carrying candidates rather than a DB failure."""

    def __init__(self, result: dict) -> None:
        self.result = result
        super().__init__(result["message"])


def resolve_area(area: str, repository: Repository | None = None, *, candidates: list[dict] | None = None) -> dict:
    """Resolve code, exact names, then literal partial names, in priority order.

    Names are case-insensitive and whitespace-trimmed. Existing DataService
    metadata may be supplied to reuse its loaded identities without another query.
    No candidate is chosen if the first matching priority contains multiple SA2s.
    """
    validate_non_empty_string(area, "area")
    query = area.strip()
    text = query.casefold()
    rows = candidates if candidates is not None else (repository or Repository()).area_position_candidates(query)
    identities = {}
    for row in rows:
        require(row, ("suburb_id", "sa2_code", "suburb_name", "short_name"))
        if (type(row["suburb_id"]) is not int or not isinstance(row["sa2_code"], str)
                or not row["sa2_code"] or not isinstance(row["suburb_name"], str)
                or not row["suburb_name"].strip()
                or row["short_name"] is not None and not isinstance(row["short_name"], str)):
            raise DataIntegrityError("Invalid SA2 identity returned by the repository.")
        identity = {key: row[key] for key in ("suburb_id", "sa2_code", "suburb_name", "short_name")}
        previous = identities.get(row["sa2_code"])
        if previous is not None and previous != identity:
            raise DataIntegrityError("Conflicting identities for one SA2 code.")
        identities[row["sa2_code"]] = identity
    rows = sorted(identities.values(), key=lambda row: (row["suburb_name"].casefold(), row["sa2_code"]))
    priorities = (
        lambda row: row["sa2_code"] == query,
        lambda row: row["suburb_name"].strip().casefold() == text,
        lambda row: (row["short_name"] or "").strip().casefold() == text,
        lambda row: text in row["suburb_name"].casefold(),
        lambda row: text in (row["short_name"] or "").casefold(),
    )
    for matches_priority in priorities:
        matches = [row for row in rows if matches_priority(row)]
        if not matches:
            continue
        if len(matches) == 1:
            row = matches[0]
            return {"status": "resolved", "query": query, "area": row["suburb_name"],
                    "sa2_code": row["sa2_code"], "suburb_id": row["suburb_id"]}
        options = [{"area": row["suburb_name"], "sa2_code": row["sa2_code"]} for row in matches]
        # Include codes when canonical names alone would still be ambiguous.
        names = [option["area"] for option in options]
        labels = [f"{option['area']} ({option['sa2_code']})" if names.count(option["area"]) > 1
                  else option["area"] for option in options]
        choices = " or ".join(labels) if len(labels) == 2 else ", ".join(labels[:-1]) + ", or " + labels[-1]
        return {"status": "ambiguous", "query": query, "matches": options,
                "message": f"I found several Melbourne 2050 areas matching {query}. Do you mean {choices}?"}
    return {"status": "not_found", "query": query, "matches": [],
            "message": f"I couldn't find a Melbourne 2050 area matching {query}. Please provide another area name or SA2 code."}


def require_area(area: str, repository: Repository | None = None, *, candidates: list[dict] | None = None) -> dict:
    """Stop data reads/actions until the requested identity is uniquely resolved."""
    result = resolve_area(area, repository, candidates=candidates)
    if result["status"] != "resolved":
        raise AreaResolutionError(result)
    return result


def area_scores_from_view(area: str, year: int, repository: Repository | None = None) -> dict:
    """Resolve a validated identifier and transform the verified iteration 3 view.

    This focused path does not load factor configuration, legacy scoring tables or
    guessed detail-view columns. Missing SA2/year rows raise a clear ValueError.
    """
    repository = repository or Repository()
    years = repository.years()
    for row in years:
        require(row, ("year",))
        if type(row["year"]) is not int:
            raise DataIntegrityError("Invalid timeline year.")
    if year not in {row["year"] for row in years}:
        raise ValueError("The requested year is not present in timeline_year.")
    resolved = require_area(area, repository)
    rows = repository.area_position(resolved["sa2_code"], year)
    if not rows:
        raise ValueError("No iteration 3 data is available for this SA2 area in the requested year.")
    if len(rows) != 1:
        raise DataIntegrityError("Duplicate SA2/year rows returned by v_suburb_positions.")
    row = rows[0]
    factor_columns = {
        "population": "population_pos", "housing": "housing_pos",
        "environment": "environment_pos", "green_space": "green_space_pos",
        "education": "education_pos", "healthcare": "healthcare_pos",
        "transport": "transport_pos",
    }
    require(row, ("suburb_id", "sa2_code", "suburb_name", "short_name", "year",
                  "lga_name", "region", "centroid_lat", "centroid_lon", "housing_rent",
                  "factors_available", "factors_missing", "any_extrapolated", "any_estimated",
                  *factor_columns.values()))
    if (row["sa2_code"] != resolved["sa2_code"] or row["suburb_id"] != resolved["suburb_id"]
            or type(row["year"]) is not int or row["year"] != year):
        raise DataIntegrityError("The returned position row does not match the resolved SA2/year.")
    factors = {}
    for factor, column in factor_columns.items():
        position = number(row[column], column)
        if position is not None and not 0 <= position <= 100:
            raise DataIntegrityError("Position falls outside 0 to 100.")
        factors[factor] = {"position": position}
    factors["housing"]["raw_value"] = number(row["housing_rent"], "housing_rent")
    # Preserve the view's summaries as returned. Their names do not imply that
    # they are counts versus lists/strings, nor justify recalculating them.
    quality = {}
    for key in ("factors_available", "factors_missing"):
        value = row[key]
        quality[key] = number(value, key) if isinstance(value, Decimal) else value
    quality.update(
        any_extrapolated=boolean(row["any_extrapolated"], "any_extrapolated"),
        any_estimated=boolean(row["any_estimated"], "any_estimated"),
    )
    return {
        "area": row["suburb_name"], "short_name": row["short_name"],
        "sa2_code": row["sa2_code"], "year": row["year"], "overall_score": None,
        "location": {"lga_name": row["lga_name"], "region": row["region"],
                     "centroid_lat": number(row["centroid_lat"], "centroid_lat"),
                     "centroid_lon": number(row["centroid_lon"], "centroid_lon")},
        "factors": factors, "data_quality": quality, "value_semantics": "neutral_position",
    }


class DataService:
    """One request's metadata and fact rows; the repository is the sole I/O boundary."""

    def __init__(self, repository: Repository | None = None) -> None:
        self.repository = repository or Repository()
        self.years = self.repository.years()
        self.factors = self.repository.factors()
        self.areas = self.repository.areas()
        self.year_lookup = {}
        for row in self.years:
            require(row, ("year", "is_projection", "display_order"))
            if (type(row["year"]) is not int or not MIN_YEAR <= row["year"] <= MAX_YEAR
                    or row["year"] in self.year_lookup):
                raise DataIntegrityError("Invalid or duplicate timeline year.")
            row["is_projection"] = boolean(row["is_projection"], "is_projection")
            self.year_lookup[row["year"]] = row
        self.factor_lookup = {}
        for row in self.factors:
            require(row, ("code", "label", "is_active", "has_options", "metric_code", "unit",
                          "position_meaning", "baseline_mode", "baseline_year", "rationale"))
            if not isinstance(row["code"], str) or not row["code"] or row["code"] in self.factor_lookup:
                raise DataIntegrityError("Invalid or duplicate factor code.")
            row["is_active"] = boolean(row["is_active"], "is_active")
            row["has_options"] = boolean(row["has_options"], "has_options")
            self.factor_lookup[row["code"]] = row
        self.area_lookup = {}
        codes = set()
        for row in self.areas:
            require(row, ("suburb_id", "sa2_code", "name", "short_name", "region_code", "region_name", "lga_name"))
            if (type(row["suburb_id"]) is not int or row["suburb_id"] in self.area_lookup
                    or not isinstance(row["sa2_code"], str) or len(row["sa2_code"]) != 9
                    or not row["sa2_code"].isdigit() or row["sa2_code"] in codes
                    or not isinstance(row["name"], str) or not isinstance(row["short_name"], str)):
                raise DataIntegrityError("Invalid or duplicate SA2 identity.")
            codes.add(row["sa2_code"])
            self.area_lookup[row["suburb_id"]] = row

    def year(self, year: int) -> None:
        if year not in self.year_lookup:
            raise ValueError("The requested year is not present in timeline_year.")

    def resolve(self, identifier: str) -> dict:
        """Reuse the shared resolver while preserving full metadata for consumers."""
        resolved = require_area(identifier, candidates=[
            {**row, "suburb_name": row["name"]} for row in self.areas
        ])
        return self.area_lookup[resolved["suburb_id"]]

    def select_factors(self, factors: list[str] | None) -> list[str]:
        if factors is None:
            # climate remains active in the reference but has no usable options.
            selected = [row["code"] for row in self.factors if row["is_active"]
                        and row["has_options"] and row["code"] in SUPPORTED_FACTORS]
        else:
            selected = [canonical(factor) for factor in factors]
        if not selected:
            raise ValueError("At least one configured factor must be selected.")
        for factor in selected:
            if factor not in self.factor_lookup or not self.factor_lookup[factor]["is_active"]:
                raise ValueError(f"Factor {factor} is not active in the database configuration.")
        return selected

    def profiles(self, years: list[int], areas: list[dict], factors: list[str]) -> list[dict]:
        for year in years:
            self.year(year)
        ids = [area["suburb_id"] for area in areas]
        rows = self.repository.positions(years, ids, factors)
        lookup = {}
        for row in rows:
            require(row, ("suburb_id", "factor_code", "year", "position", "raw_value",
                          "availability", "quality_flag", "is_extrapolated"))
            if (type(row["suburb_id"]) is not int or type(row["year"]) is not int
                    or not isinstance(row["factor_code"], str)):
                raise DataIntegrityError("Invalid position row identity.")
            key = (row["suburb_id"], row["year"], row["factor_code"])
            if key in lookup:
                raise DataIntegrityError("Duplicate suburb/factor/year position rows.")
            if row["suburb_id"] not in ids or row["year"] not in years or row["factor_code"] not in factors:
                raise DataIntegrityError("Position rows fall outside the requested query scope.")
            lookup[key] = row
        profiles = []
        for area in areas:
            for year in years:
                values = {factor: self.factor_value(
                    self.factor_lookup[factor], lookup.get((area["suburb_id"], year, factor))
                ) for factor in factors}
                profiles.append({
                    "area": area["name"], "sa2_code": area["sa2_code"], "year": year,
                    "is_projection": self.year_lookup[year]["is_projection"],
                    "livability_score": None, "livability_status": "methodology_unavailable",
                    "livability_reason": OVERALL_REASON, "value_semantics": "neutral_position",
                    "factors": values,
                    "factors_available": [factor for factor, value in values.items()
                                          if value["availability"] == "available"],
                    "any_extrapolated": any(value["is_extrapolated"] is True for value in values.values()),
                    "any_estimated": any(value["quality_flag"] == "estimated" for value in values.values()),
                })
        return profiles

    @staticmethod
    def factor_value(config: dict, row: dict | None) -> dict:
        position = raw = stored_raw = None
        availability, quality, extrapolated = "not_recorded", None, None
        if row is not None:
            availability = row["availability"]
            if availability not in ("available", "insufficient_data"):
                raise DataIntegrityError("Unknown position availability value.")
            position = number(row["position"], "position")
            if position is not None and not 0 <= position <= 100:
                raise DataIntegrityError("Position falls outside 0 to 100.")
            if (availability == "available") != (position is not None):
                raise DataIntegrityError("Position and availability disagree.")
            stored_raw = number(row["raw_value"], "raw_value")
            raw = abs(stored_raw) if stored_raw is not None and config["code"] in (
                "environment", "healthcare"
            ) else stored_raw
            quality = row["quality_flag"]
            if quality not in (None, "ok", "estimated", "modelled"):
                raise DataIntegrityError("Unknown position quality flag.")
            extrapolated = boolean(row["is_extrapolated"], "is_extrapolated")
        indicators = {}
        if config["metric_code"] is not None:
            indicators[config["metric_code"]] = {"value": raw, "unit": config["unit"]}
        return {
            "score": None, "position": position, "raw_value": raw,
            "stored_raw_value": stored_raw, "indicators": indicators,
            "availability": availability, "quality_flag": quality,
            "is_extrapolated": extrapolated, "label": config["label"],
            "unit": config["unit"], "position_meaning": config["position_meaning"],
            "baseline_mode": config["baseline_mode"], "baseline_year": config["baseline_year"],
            "rationale": config["rationale"],
        }

    def area_scores(self, area: str, year: int) -> dict:
        return self.profiles([year], [self.resolve(area)], self.select_factors(None))[0]

    def compare(self, areas: list[str], year: int, factors: list[str] | None) -> dict:
        resolved = [self.resolve(area) for area in areas]
        if len({area["suburb_id"] for area in resolved}) != len(resolved):
            raise ValueError("Comparison identifiers must resolve to distinct SA2 areas.")
        selected = self.select_factors(factors)
        return {"year": year, "areas": self.profiles([year], resolved, selected),
                "factors_used": selected, "value_semantics": "neutral_position"}

    def timeseries(self, area: str, factor: str | None) -> dict:
        selected = self.select_factors([factor] if factor is not None else None)
        resolved = self.resolve(area)
        canonical_factor = canonical(factor) if factor is not None else None
        years = sorted(self.year_lookup)
        series = []
        for profile in self.profiles(years, [resolved], selected):
            item = {"year": profile["year"], "score": None, "is_projection": profile["is_projection"]}
            if canonical_factor is None:
                item.update(status="methodology_unavailable", position=None, factors=profile["factors"])
            else:
                item.update(profile["factors"][canonical_factor])
            series.append(item)
        return {"area": resolved["name"], "sa2_code": resolved["sa2_code"],
                "factor": canonical_factor, "series": series, "value_semantics": "neutral_position",
                "reason": OVERALL_REASON if factor is None else None}

    @staticmethod
    def complete(profile: dict, factors: list[str]) -> bool:
        return all(profile["factors"][factor]["availability"] == "available" for factor in factors)

    def search(self, year: int, constraints: dict, factors: list[str] | None) -> dict:
        constraints = {canonical(key): value for key, value in constraints.items()}
        selected = self.select_factors(factors)
        needed = list(dict.fromkeys([*selected, *self.select_factors(list(constraints))])) if constraints else selected
        profiles = self.profiles([year], self.areas, needed)
        matches = [profile for profile in profiles if self.complete(profile, needed) and all(
            bounds.get("min", 0) <= profile["factors"][factor]["position"] <= bounds.get("max", 100)
            for factor, bounds in constraints.items()
        )]
        return {"year": year, "constraints": constraints, "matches": matches,
                "factors_used": needed, "value_semantics": "neutral_position",
                "excluded_incomplete_count": sum(not self.complete(p, needed) for p in profiles)}

    def top(self, year: int, factor: str | None, limit: int) -> dict:
        self.year(year)
        if factor is None:
            return unavailable("areas", year=year, factor=None, limit=limit)
        selected = self.select_factors([factor])
        factor = selected[0]
        profiles = self.profiles([year], self.areas, selected)
        eligible = [p for p in profiles if self.complete(p, selected)]
        ordered = sorted(eligible, key=lambda p: (-p["factors"][factor]["position"], p["sa2_code"]))
        return {"year": year, "factor": factor, "limit": limit, "areas": ordered[:limit],
                "ranking_basis": "position_descending", "value_semantics": "neutral_position",
                "is_preference_ranking": False,
                "warning": "Highest axis positions, not best or most liveable areas. Read position_meaning.",
                "excluded_incomplete_count": len(profiles) - len(eligible)}

    def changes(self, start: int, end: int, factor: str | None, limit: int, direction: str) -> dict:
        self.year(start)
        self.year(end)
        fields = {"start_year": start, "end_year": end,
                  "factor": canonical(factor) if factor else None, "direction": direction}
        selected = self.select_factors([factor]) if factor is not None else None
        if factor is None or direction in ("improvement", "decline"):
            return unavailable("areas", "Neutral position changes do not establish improvement or decline. "
                               "Select a factor and request increase/decrease for descriptive axis changes; "
                               "overall changes require a preference methodology.", **fields)
        profiles = self.profiles([start, end], self.areas, selected)
        pairs = {}
        for profile in profiles:
            pairs.setdefault(profile["sa2_code"], {})[profile["year"]] = profile
        changes, incomplete = [], 0
        for code, pair in pairs.items():
            before, after = pair[start], pair[end]
            if not self.complete(before, selected) or not self.complete(after, selected):
                incomplete += 1
                continue
            first, last = before["factors"][selected[0]], after["factors"][selected[0]]
            change = round(last["position"] - first["position"], 2)
            if (direction == "increase" and change <= 0) or (direction == "decrease" and change >= 0):
                continue
            changes.append({"area": before["area"], "sa2_code": code,
                            "start_position": first["position"], "end_position": last["position"],
                            "position_change": change, "start": first, "end": last})
        changes.sort(key=lambda row: ((-1 if direction == "increase" else 1) * row["position_change"], row["sa2_code"]))
        return {**fields, "areas": changes[:limit], "value_semantics": "neutral_position",
                "excluded_incomplete_count": incomplete,
                "warning": "Per-year percentile changes are relative ranks, not changes in native units."}

    def recommend(self, year: int, weights: dict, excluded: list[str], limit: int) -> dict:
        self.year(year)
        weights = {canonical(key): value for key, value in weights.items()}
        excluded = [canonical(key) for key in excluded]
        self.select_factors(list(weights))
        if excluded:
            self.select_factors(excluded)
        selected = [key for key, value in weights.items() if value > 0 and key not in excluded]
        if not selected:
            raise ValueError("At least one non-excluded factor must have positive weight.")
        profiles = self.profiles([year], self.areas, selected)
        eligible_count = sum(self.complete(profile, selected) for profile in profiles)
        return unavailable(
            "recommendations", year=year, weights=weights, excluded_factors=excluded, limit=limit,
            eligible_area_count=eligible_count, excluded_incomplete_count=len(profiles) - eligible_count,
            required_inputs=["factor option choices and any at_most user values", "approved preference-match and aggregation formula"],
        )

    def similar(self, area: str, year: int, factors: list[str] | None, limit: int) -> dict:
        selected = self.select_factors(factors)
        reference = self.resolve(area)
        profiles = self.profiles([year], self.areas, selected)
        reference_profile = next(profile for profile in profiles if profile["sa2_code"] == reference["sa2_code"])
        candidates = [profile for profile in profiles if profile["sa2_code"] != reference["sa2_code"]]
        complete_reference = self.complete(reference_profile, selected)
        return unavailable(
            "similar_areas", "The database reference does not define a similarity metric or weighting policy.",
            reference_area=reference["name"], year=year, factors=selected, limit=limit,
            reference_profile=reference_profile, reference_complete=complete_reference,
            eligible_area_count=sum(self.complete(p, selected) for p in candidates) if complete_reference else 0,
        )

    def metadata(self, query_type: str | None) -> dict:
        result = {}
        requested = METADATA_QUERIES if query_type is None else {query_type}
        if "available_years" in requested:
            result["available_years"] = sorted(self.year_lookup)
            result["timeline"] = self.years
        if "available_factors" in requested:
            result["available_factors"] = [row["code"] for row in self.factors if row["is_active"]]
            result["factor_definitions"] = self.factors
            result["factor_aliases"] = dict(FACTOR_ALIASES)
        if "geographic_scope" in requested:
            result["geographic_scope"] = {"name": "Greater Melbourne", "geography": "ABS SA2", "area_count": len(self.areas)}
        if "areas" in requested:
            result["areas"] = [{key: value for key, value in area.items() if key != "suburb_id"} for area in self.areas]
        if "data_availability" in requested:
            availability = self.repository.availability()
            seen = set()
            for row in availability:
                require(row, ("year", "factor_code", "availability", "area_count"))
                if (type(row["year"]) is not int or row["year"] not in self.year_lookup
                        or not isinstance(row["factor_code"], str) or row["factor_code"] not in self.factor_lookup
                        or row["availability"] not in ("available", "insufficient_data")
                        or type(row["area_count"]) is not int or not 0 <= row["area_count"] <= len(self.areas)):
                    raise DataIntegrityError("Invalid availability summary.")
                key = (row["year"], row["factor_code"], row["availability"])
                if key in seen:
                    raise DataIntegrityError("Duplicate availability summary.")
                seen.add(key)
            result["data_availability"] = availability
        if "preference_config" in requested:
            options = self.repository.options()
            for option in options:
                require(option, ("factor_code", "code", "label", "target_position", "match_type"))
                option["target_position"] = number(option["target_position"], "target_position")
                if not isinstance(option["factor_code"], str) or option["factor_code"] not in self.factor_lookup:
                    raise DataIntegrityError("Unknown factor in preference options.")
                if option["match_type"] not in ("closest", "at_most"):
                    raise DataIntegrityError("Unknown factor option match type.")
                if option["match_type"] == "closest" and option["target_position"] not in (0, 50, 100):
                    raise DataIntegrityError("Invalid closest option target position.")
            defaults = self.repository.default_preferences()
            for row in defaults:
                require(row, ("preference_set_id", "label", "factor_code", "weight_value", "user_value", "option_code"))
                row["user_value"] = number(row["user_value"], "user_value")
                if type(row["preference_set_id"]) is not int:
                    raise DataIntegrityError("Invalid default preference set identity.")
                if row["factor_code"] is not None:
                    if (not isinstance(row["factor_code"], str) or row["factor_code"] not in self.factor_lookup
                            or type(row["weight_value"]) is not int or not 1 <= row["weight_value"] <= 5):
                        raise DataIntegrityError("Invalid stored default preference weight.")
            if len({row["preference_set_id"] for row in defaults}) > 1:
                raise DataIntegrityError("Multiple default preference sets were returned.")
            result["preference_config"] = {"options": options, "default_preferences": defaults,
                                            "methodology_status": "unavailable"}
        return result
