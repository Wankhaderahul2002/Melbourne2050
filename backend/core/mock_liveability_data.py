from .liveability_constants import FACTOR_DEFINITIONS


# TODO: Replace this dummy data with Rui's DS/AI area scores when available.
MOCK_AREAS = [
    {
        "area_id": 1,
        "asgs_code": "MOCK001",
        "name": "Northcote",
        "factor_scores": {factor: 50 for factor in FACTOR_DEFINITIONS},
    },
    {
        "area_id": 2,
        "asgs_code": "MOCK002",
        "name": "Footscray",
        "factor_scores": {factor: 50 for factor in FACTOR_DEFINITIONS},
    },
    {
        "area_id": 3,
        "asgs_code": "MOCK003",
        "name": "Dandenong",
        "factor_scores": {factor: 50 for factor in FACTOR_DEFINITIONS},
    },
    {
        "area_id": 4,
        "asgs_code": "MOCK004",
        "name": "Werribee",
        "factor_scores": {factor: 50 for factor in FACTOR_DEFINITIONS},
    },
]
