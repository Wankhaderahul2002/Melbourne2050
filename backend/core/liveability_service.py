from .area_data import get_area_records
from .liveability_constants import FACTOR_DEFINITIONS, SUPPORTED_YEARS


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


def calculate_area_liveability(year, weights):
    # TODO: Replace this dummy calculation with Rui's DS/AI implementation.
    factor_scores = {
        factor: 50
        for factor in FACTOR_DEFINITIONS
    }

    return [
        {
            "area_id": area_record["area_id"],
            "asgs_code": area_record["sa2_code"],
            "sa2_code": area_record["sa2_code"],
            "name": area_record["name"],
            "factor_scores": factor_scores.copy(),
        }
        for area_record in get_area_records()
    ]


def calculate_liveability_for_supported_years(weights):
    return [
        {
            "year": year,
            "areas": calculate_area_liveability(year, weights),
        }
        for year in SUPPORTED_YEARS
    ]
