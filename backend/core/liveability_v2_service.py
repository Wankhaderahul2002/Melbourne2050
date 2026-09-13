from django.db import connection

from .area_data import get_area_records
from .liveability_constants import CURRENT_YEAR, SUPPORTED_YEARS
from .liveability_v2_content import LIVEABILITY_V2_FACTOR_KEYS


def _empty_factor_scores():
    return {
        factor_key: None
        for factor_key in LIVEABILITY_V2_FACTOR_KEYS
    }


def _to_float_score(score):
    if score is None:
        return None

    return float(score)


def get_liveability_v2_factor_score_lookup():
    factor_placeholders = ", ".join(["%s"] * len(LIVEABILITY_V2_FACTOR_KEYS))
    year_placeholders = ", ".join(["%s"] * len(SUPPORTED_YEARS))
    query = f"""
        SELECT
            s.sa2_code,
            sfs.year,
            f.code,
            MAX(sfs.score) AS score
        FROM suburb_factor_score sfs
        JOIN suburb s
            ON s.suburb_id = sfs.suburb_id
        JOIN factor f
            ON f.factor_id = sfs.factor_id
        WHERE f.code IN ({factor_placeholders})
            AND sfs.year IN ({year_placeholders})
        GROUP BY
            s.suburb_id,
            s.sa2_code,
            sfs.year,
            f.code
        ORDER BY
            s.sa2_code,
            sfs.year,
            f.code
    """
    query_params = [*LIVEABILITY_V2_FACTOR_KEYS, *SUPPORTED_YEARS]

    with connection.cursor() as cursor:
        cursor.execute(query, query_params)
        rows = cursor.fetchall()

    score_lookup = {}

    for sa2_code, year, factor_code, score in rows:
        factor_code = str(factor_code)

        if factor_code not in LIVEABILITY_V2_FACTOR_KEYS:
            continue

        lookup_key = (str(sa2_code), int(year))
        factor_scores = score_lookup.setdefault(lookup_key, _empty_factor_scores())
        factor_scores[factor_code] = _to_float_score(score)

    return score_lookup


def get_liveability_v2_area_scores(year, score_lookup=None):
    if score_lookup is None:
        score_lookup = get_liveability_v2_factor_score_lookup()

    area_results = []

    for area_record in get_area_records():
        lookup_key = (area_record["sa2_code"], year)
        factor_scores = _empty_factor_scores()
        factor_scores.update(score_lookup.get(lookup_key, {}))

        area_results.append({
            "sa2_code": area_record["sa2_code"],
            "name": area_record["name"],
            "factor_scores": factor_scores,
        })

    return area_results


def get_liveability_v2_scores():
    score_lookup = get_liveability_v2_factor_score_lookup()

    return [
        {
            "year": year,
            "data_type": "current" if year == CURRENT_YEAR else "projection",
            "areas": get_liveability_v2_area_scores(year, score_lookup),
        }
        for year in SUPPORTED_YEARS
    ]
