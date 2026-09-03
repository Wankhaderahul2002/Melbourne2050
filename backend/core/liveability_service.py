from django.db import connection

from .area_data import get_area_records
from .liveability_constants import CALCULATION_YEARS


class MissingFactorScoreError(RuntimeError):
    pass


def calculate_weighted_average(factor_scores, weights):
    """Return a normalised weighted average for the supplied factor scores."""
    total_weight = sum(weights.values())

    if total_weight == 0:
        return 0.0

    weighted_total = sum(
        factor_scores[factor] * weight
        for factor, weight in weights.items()
    )

    return round(weighted_total / total_weight, 1)


def _to_float_score(score, factor, sa2_code, year):
    if score is None:
        raise MissingFactorScoreError(
            f"Missing {factor} score for SA2 {sa2_code} in {year}."
        )

    return float(score)


def get_factor_score_lookup():
    year_placeholders = ", ".join(["%s"] * len(CALCULATION_YEARS))
    query = f"""
        SELECT
            s.sa2_code,
            sfs.year,
            MAX(CASE WHEN f.code = 'population' THEN sfs.score END) AS population_score,
            MAX(CASE WHEN f.code = 'housing' THEN sfs.score END) AS housing_score,
            MAX(CASE WHEN f.code = 'climate' THEN sfs.score END) AS climate_score
        FROM suburb_factor_score sfs
        JOIN suburb s
            ON s.suburb_id = sfs.suburb_id
        JOIN factor f
            ON f.factor_id = sfs.factor_id
        WHERE f.code IN ('population', 'housing', 'climate')
            AND sfs.year IN ({year_placeholders})
        GROUP BY
            s.suburb_id,
            s.sa2_code,
            sfs.year
        ORDER BY
            s.sa2_code,
            sfs.year
    """

    with connection.cursor() as cursor:
        cursor.execute(query, CALCULATION_YEARS)
        rows = cursor.fetchall()

    return {
        (str(sa2_code), int(year)): {
            "population": _to_float_score(
                population_score,
                "population",
                sa2_code,
                year,
            ),
            "housing": _to_float_score(
                housing_score,
                "housing",
                sa2_code,
                year,
            ),
            "climate": _to_float_score(
                climate_score,
                "climate",
                sa2_code,
                year,
            ),
        }
        for (
            sa2_code,
            year,
            population_score,
            housing_score,
            climate_score,
        ) in rows
    }


def calculate_area_liveability(year, weights, score_lookup=None):
    if score_lookup is None:
        score_lookup = get_factor_score_lookup()

    area_results = []

    for area_record in get_area_records():
        lookup_key = (area_record["sa2_code"], year)
        factor_scores = score_lookup.get(lookup_key)

        if factor_scores is None:
            raise MissingFactorScoreError(
                f"Missing factor scores for SA2 {area_record['sa2_code']} in {year}."
            )

        area_results.append({
            "area_id": area_record["area_id"],
            "asgs_code": area_record["sa2_code"],
            "sa2_code": area_record["sa2_code"],
            "name": area_record["name"],
            "factor_scores": factor_scores.copy(),
        })

    return area_results


def calculate_liveability_for_supported_years(weights):
    score_lookup = get_factor_score_lookup()

    return [
        {
            "year": year,
            "areas": calculate_area_liveability(year, weights, score_lookup),
        }
        for year in CALCULATION_YEARS
    ]
