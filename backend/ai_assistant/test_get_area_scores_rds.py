"""Opt-in, read-only EC2 smoke test; no test database is created.

From backend on EC2:
python -m ai_assistant.test_get_area_scores_rds --run-on-ec2
Add --include-comparison-timeseries to validate the next two data tools as well.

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
    parser.add_argument("--include-comparison-timeseries", action="store_true", help="Check comparison and timeseries against confirmed view rows.")
    args = parser.parse_args()
    if not args.run_on_ec2:
        parser.error("Live database testing requires --run-on-ec2; do not run it locally.")
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    import django
    django.setup()
    from .repository import DataAccessError, DataIntegrityError, DatabaseExecutionPending
    try:
        run()
        if args.include_comparison_timeseries:
            run_comparison_and_timeseries()
    except (DataAccessError, DataIntegrityError, DatabaseExecutionPending, ValueError, AssertionError) as exc:
        print(f"FAIL: {exc}")
        return 1
    return 0


def run_comparison_and_timeseries() -> None:
    """Cross-check existing base-table tools against the verified view; no writes."""
    from .functions import compare_areas, get_area_scores, get_area_timeseries
    from .repository import DataAccessError, Repository, execute_read

    year = 2042
    rows = execute_read("""
        SELECT DISTINCT sa2_code FROM v_suburb_positions
        WHERE year = %s ORDER BY sa2_code LIMIT 2
    """, (year,))
    if len(rows) != 2:
        raise DataAccessError("Comparison validation requires two confirmed SA2 rows for 2042.")
    codes = [row["sa2_code"] for row in rows]
    expected = {code: get_area_scores(code, year) for code in codes}
    factors = list(expected[codes[0]]["factors"])
    comparison = compare_areas(codes, year, factors)
    assert [row["sa2_code"] for row in comparison["areas"]] == codes
    for profile in comparison["areas"]:
        baseline = expected[profile["sa2_code"]]
        assert profile["year"] == year and profile["livability_score"] is None
        for factor in factors:
            assert profile["factors"][factor]["position"] == baseline["factors"][factor]["position"], factor
        assert profile["factors"]["housing"]["raw_value"] == baseline["factors"]["housing"]["raw_value"]

    repository = Repository()
    timeline = get_area_timeseries(codes[0], "housing")
    assert timeline["sa2_code"] == codes[0] and timeline["factor"] == "housing"
    assert [point["year"] for point in timeline["series"]] == sorted(row["year"] for row in repository.years())
    for point in timeline["series"]:
        assert point["score"] is None
        view_rows = repository.area_position(codes[0], point["year"])
        if not view_rows:
            assert point["position"] is None
            continue
        assert len(view_rows) == 1
        stored = view_rows[0]
        for field, column in (("position", "housing_pos"), ("raw_value", "housing_rent")):
            value = stored[column]
            assert point[field] == (None if value is None else float(value)), (point["year"], field)
    all_factors = get_area_timeseries(codes[0])
    point = next(row for row in all_factors["series"] if row["year"] == year)
    assert point["score"] is None
    for factor in factors:
        assert point["factors"][factor]["position"] == expected[codes[0]]["factors"][factor]["position"]
    for result in (comparison, timeline, all_factors):
        json.dumps(result, allow_nan=False)
    print("PASS: compare_areas and get_area_timeseries match confirmed Iteration 3 view data.")


if __name__ == "__main__":
    raise SystemExit(main())
