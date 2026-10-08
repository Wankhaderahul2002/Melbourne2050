"""Identifiers documented in the October 5, 2026 database reference."""

SUPPORTED_FACTORS = {
    "housing", "climate", "population", "green_space", "healthcare",
    "environment", "education", "transport",
}

# Keep the older assistant wording usable without querying a nonexistent code.
FACTOR_ALIASES = {"schools": "education"}
MIN_YEAR = 2026
MAX_YEAR = 2052
METADATA_QUERIES = {
    "available_years", "available_factors", "geographic_scope", "areas",
    "data_availability", "preference_config",
}
