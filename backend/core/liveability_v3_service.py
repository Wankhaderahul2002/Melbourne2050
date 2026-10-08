from django.db import connection

from .area_data import get_area_records
from .liveability_constants import CURRENT_YEAR, SUPPORTED_YEARS
from .liveability_v3_content import (
    LIVEABILITY_V3_DATABASE_OPTION_FACTOR_KEYS,
    LIVEABILITY_V3_FACTOR_KEYS,
    get_liveability_v3_config as get_liveability_v3_static_config,
)


DISTANCE_FACTOR_KEYS = {"environment", "healthcare"}


class LiveabilityV3DataSourceError(RuntimeError):
    pass


def _missing_factor(is_extrapolated=False, availability="insufficient_data"):
    return {
        "position": None,
        "value": None,
        "availability": availability,
        "quality_flag": None,
        "is_extrapolated": bool(is_extrapolated),
    }


def _normalise_factor(
    factor_key,
    position,
    value,
    availability,
    quality_flag,
    is_extrapolated,
):
    if position is None or value is None or availability != "available":
        missing_availability = availability
        if not missing_availability or missing_availability == "available":
            missing_availability = "insufficient_data"

        return _missing_factor(
            availability=missing_availability,
            is_extrapolated=is_extrapolated,
        )

    numeric_value = float(value)
    if factor_key in DISTANCE_FACTOR_KEYS:
        numeric_value = abs(numeric_value)

    return {
        "position": float(position),
        "value": numeric_value,
        "availability": availability,
        "quality_flag": quality_flag,
        "is_extrapolated": bool(is_extrapolated),
    }


def build_liveability_v3_position_lookup(rows):
    """Build a lookup from schema-neutral I3 records.

    Each record must expose sa2_code, year, factor_key, position, value,
    availability, quality_flag and is_extrapolated.
    """
    lookup = {}

    for row in rows:
        factor_key = str(row["factor_key"])
        if factor_key not in LIVEABILITY_V3_FACTOR_KEYS:
            continue

        year = int(row["year"])
        if year not in SUPPORTED_YEARS:
            continue

        lookup_key = (str(row["sa2_code"]), year)
        factors = lookup.setdefault(lookup_key, {})

        if factor_key in factors:
            raise LiveabilityV3DataSourceError(
                "Duplicate position row for "
                f"sa2_code={lookup_key[0]}, year={lookup_key[1]}, "
                f"factor={factor_key}."
            )

        factors[factor_key] = _normalise_factor(
            factor_key=factor_key,
            position=row["position"],
            value=row["value"],
            availability=row["availability"],
            quality_flag=row["quality_flag"],
            is_extrapolated=row["is_extrapolated"],
        )

    return lookup


def _build_area_position(area_record, year, position_lookup):
    stored_factors = position_lookup.get((area_record["sa2_code"], year), {})
    factors = {
        factor_key: stored_factors.get(factor_key, _missing_factor())
        for factor_key in LIVEABILITY_V3_FACTOR_KEYS
    }
    available_factors = [
        factor
        for factor in factors.values()
        if factor["availability"] == "available"
    ]

    return {
        "sa2_code": area_record["sa2_code"],
        "name": area_record["name"],
        "factors_available": len(available_factors),
        "any_estimated": any(
            factor["quality_flag"] == "estimated"
            for factor in factors.values()
        ),
        "any_extrapolated": any(
            factor["is_extrapolated"]
            for factor in factors.values()
        ),
        "factors": factors,
    }


def build_liveability_v3_positions(rows, area_records=None):
    position_lookup = build_liveability_v3_position_lookup(rows)
    records = get_area_records() if area_records is None else area_records

    return [
        {
            "year": year,
            "data_type": "current" if year == CURRENT_YEAR else "projection",
            "areas": [
                _build_area_position(area_record, year, position_lookup)
                for area_record in records
            ],
        }
        for year in SUPPORTED_YEARS
    ]


def get_liveability_v3_preference_options():
    factor_placeholders = ", ".join(
        ["%s"] * len(LIVEABILITY_V3_DATABASE_OPTION_FACTOR_KEYS)
    )
    query = f"""
        SELECT
            factor_code,
            option_code,
            option_label,
            option_order,
            target_position
        FROM v_preference_config
        WHERE factor_code IN ({factor_placeholders})
            AND option_code IS NOT NULL
        ORDER BY
            factor_code,
            option_order,
            option_id
    """
    query_params = list(LIVEABILITY_V3_DATABASE_OPTION_FACTOR_KEYS)

    with connection.cursor() as cursor:
        cursor.execute(query, query_params)
        rows = cursor.fetchall()

    options = {
        factor_key: []
        for factor_key in LIVEABILITY_V3_DATABASE_OPTION_FACTOR_KEYS
    }
    for factor_code, option_code, option_label, option_order, target_position in rows:
        factor_key = str(factor_code)
        if factor_key not in options:
            continue

        options[factor_key].append({
            "key": str(option_code),
            "label": str(option_label),
            "order": int(option_order),
            "target_position": float(target_position),
            "user_value": None,
        })

    return options


def get_liveability_v3_config():
    return get_liveability_v3_static_config(
        get_liveability_v3_preference_options()
    )


def get_liveability_v3_position_rows():
    factor_placeholders = ", ".join(["%s"] * len(LIVEABILITY_V3_FACTOR_KEYS))
    year_placeholders = ", ".join(["%s"] * len(SUPPORTED_YEARS))
    query = f"""
        SELECT
            sa2_code,
            suburb_name,
            year,
            factor_code,
            raw_value,
            position,
            availability,
            quality_flag,
            is_extrapolated
        FROM v_position_detail
        WHERE factor_code IN ({factor_placeholders})
            AND year IN ({year_placeholders})
        ORDER BY
            year,
            sa2_code,
            factor_code
    """
    query_params = [*LIVEABILITY_V3_FACTOR_KEYS, *SUPPORTED_YEARS]

    with connection.cursor() as cursor:
        cursor.execute(query, query_params)
        rows = cursor.fetchall()

    return [
        {
            "sa2_code": str(sa2_code),
            "name": str(suburb_name),
            "year": int(year),
            "factor_key": str(factor_code),
            "value": raw_value,
            "position": position,
            "availability": availability,
            "quality_flag": quality_flag,
            "is_extrapolated": is_extrapolated,
        }
        for (
            sa2_code,
            suburb_name,
            year,
            factor_code,
            raw_value,
            position,
            availability,
            quality_flag,
            is_extrapolated,
        ) in rows
    ]


def get_liveability_v3_positions():
    return build_liveability_v3_positions(get_liveability_v3_position_rows())
