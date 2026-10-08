"""Opt-in, read-only EC2 smoke test; no test database is created.

From backend on EC2:
AI_ASSISTANT_DB_ENABLED=true python -m ai_assistant.test_get_area_scores_rds --run-on-ec2

The suburb is selected from actual 2042 view rows, never an assumed display name.
Importing this module makes no database or Gemini request.
"""

import argparse
import json
import os


def run() -> dict:
    """Verify a confirmed real SA2's public response against its stored 2042 row."""
    from .functions import get_area_scores
    from .repository import DataAccessError, Repository, execute_read

    year = 2042
    candidates = execute_read("""
        SELECT sa2_code FROM v_suburb_positions
        WHERE year = %s ORDER BY sa2_code LIMIT 1
    """, (year,))
    if not candidates:
        raise DataAccessError("No confirmed suburb/year row exists in v_suburb_positions for 2042.")
    code = candidates[0]["sa2_code"]
    stored_rows = Repository().area_position(code, year)
    if len(stored_rows) != 1:
        raise AssertionError("Expected exactly one view row for the selected SA2/year.")
    stored = stored_rows[0]
    result = get_area_scores(code, year)
    assert result["sa2_code"] == code
    assert result["area"] == stored["suburb_name"]
    assert result["short_name"] == stored["short_name"]
    assert result["year"] == year
    assert result["overall_score"] is None
    assert set(result["factors"]) == {
        "population", "housing", "environment", "green_space",
        "education", "healthcare", "transport",
    }
    for field in ("lga_name", "region"):
        assert result["location"][field] == stored[field]
    for field in ("centroid_lat", "centroid_lon"):
        value = stored[field]
        assert result["location"][field] == (None if value is None else float(value))
    for factor, detail in result["factors"].items():
        value = stored[f"{factor}_pos"]
        assert detail["position"] == (None if value is None else float(value))
    rent = stored["housing_rent"]
    assert result["factors"]["housing"]["raw_value"] == (None if rent is None else float(rent))
    for field in ("factors_available", "factors_missing"):
        assert result["data_quality"][field] == stored[field]
    for field in ("any_extrapolated", "any_estimated"):
        assert result["data_quality"][field] == bool(stored[field])
    json.dumps(result, allow_nan=False)
    print("PASS: get_area_scores for a confirmed SA2 in 2042 matches v_suburb_positions.")
    print(json.dumps(result, indent=2, allow_nan=False))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-on-ec2", action="store_true", help="Explicitly permit the live read-only test on EC2.")
    args = parser.parse_args()
    if not args.run_on_ec2:
        parser.error("Live database testing requires --run-on-ec2; do not run it locally.")
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    import django
    django.setup()
    from .repository import DataAccessError, DataIntegrityError, DatabaseExecutionPending
    try:
        run()
    except (DataAccessError, DataIntegrityError, DatabaseExecutionPending, ValueError, AssertionError) as exc:
        print(f"FAIL: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
