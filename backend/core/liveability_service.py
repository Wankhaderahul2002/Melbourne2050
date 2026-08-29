from .mock_liveability_data import MOCK_AREAS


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
    return [
        {
            "area_id": area["area_id"],
            "asgs_code": area["asgs_code"],
            "name": area["name"],
            "year": year,
            "factor_scores": area["factor_scores"],
            "weights": weights,
            "liveability_score": calculate_weighted_average(
                area["factor_scores"],
                weights,
            ),
        }
        for area in MOCK_AREAS
    ]
