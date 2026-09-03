CURRENT_YEAR = 2026

PROJECTION_YEARS = [2027, 2032, 2037, 2042, 2047, 2052]
SUPPORTED_YEARS = [CURRENT_YEAR, *PROJECTION_YEARS]
CALCULATION_YEARS = list(range(CURRENT_YEAR, 2053))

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
    "Some liveability responses still include temporary or mock values while "
    "the DS/AI implementation is pending."
)
