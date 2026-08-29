CURRENT_YEAR = 2026

# Temporary assumption until Rui provides the real supported projection years.
SUPPORTED_YEARS = [2026, 2030, 2035, 2040, 2045, 2050]

WEIGHT_MIN = 1
WEIGHT_MAX = 5
WEIGHT_DEFAULT = 3

FACTOR_DEFINITIONS = {
    "population": {
        "label": "Population",
        "description": "Mock population pressure and service-demand factor.",
    },
    "housing": {
        "label": "Housing",
        "description": "Mock housing availability and affordability factor.",
    },
    "climate": {
        "label": "Climate",
        "description": "Mock climate resilience and exposure factor.",
    },
}

DEFAULT_WEIGHTS = {
    factor: WEIGHT_DEFAULT
    for factor in FACTOR_DEFINITIONS
}

MOCK_NOTICE = (
    "Liveability data and calculation are mock values while the DS/AI "
    "implementation is pending."
)
