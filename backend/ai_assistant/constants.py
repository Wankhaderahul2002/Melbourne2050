"""Identifiers documented in the October 5, 2026 database reference."""

SUPPORTED_FACTORS = {
    "housing", "climate", "population", "green_space", "healthcare",
    "environment", "education", "transport",
}

# Keep the older assistant wording usable without querying a nonexistent code.
FACTOR_ALIASES = {"schools": "education"}
POSITION_FACTORS = ("population", "housing", "environment", "green_space", "education", "healthcare", "transport")
MAX_LIMIT = 100
MAX_COMPARISON_AREAS = 20
MIN_YEAR = 2026
MAX_YEAR = 2052
METADATA_QUERIES = {
    "available_years", "available_factors", "geographic_scope", "areas",
    "data_availability", "preference_config",
}

METADATA_ALIASES = {"years": "available_years", "factors": "available_factors", "factor_definitions": "available_factors", "projection_metadata": "available_years"}
METADATA_QUERIES |= set(METADATA_ALIASES) | {"position_semantics", "methodology"}
