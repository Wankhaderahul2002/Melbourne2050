"""Opt-in read-only EC2 validation of all nine data tools; no Gemini calls.

python -m ai_assistant.test_all_functions_rds --run-on-ec2 --tool all
Input years and canonical codes are discovered from the live database.
"""

import argparse
import json
import os

DATA_TOOLS = ("get_area_scores", "compare_areas", "get_area_timeseries", "search_areas",
              "get_top_areas", "get_change_rankings", "recommend_areas", "find_similar_areas",
              "get_data_metadata")


def inputs() -> dict:
    from .constants import POSITION_FACTORS
    from .data_service import resolve_area
    from .repository import Repository, DataAccessError, execute_read

    repository = Repository()
    timeline = {row["year"] for row in repository.years()}
    view_years = {row["year"] for row in execute_read("SELECT DISTINCT year FROM v_suburb_positions", ())}
    years = sorted(timeline & view_years)
    if not years:
        raise DataAccessError("No timeline years have confirmed view data.")
    year = 2042 if 2042 in years else years[-1]
    codes = [row["sa2_code"] for row in execute_read(
        "SELECT DISTINCT sa2_code FROM v_suburb_positions WHERE year = %s ORDER BY sa2_code", (year,))]
    preferred = []
    for name in ("Clayton - Central", "Clayton (North) - Notting Hill"):
        match = resolve_area(name, repository)
        if match["status"] == "resolved" and match["sa2_code"] in codes:
            preferred.append(match["sa2_code"])
    codes = list(dict.fromkeys(preferred + codes))
    factors = [row["code"] for row in repository.factors() if row["is_active"] and row["code"] in POSITION_FACTORS]
    if not codes or not factors:
        raise DataAccessError("No confirmed areas or active position factors are available.")
    factor = "transport" if "transport" in factors else factors[0]
    return {"years": years, "year": year, "codes": codes, "factor": factor, "factors": factors}


def run_tool(name: str, seed: dict | None = None) -> dict:
    from .dispatcher import execute_function
    from .repository import DataAccessError

    if name not in DATA_TOOLS:
        raise ValueError("Unknown live validation tool.")
    seed = seed or inputs()
    year, codes, factor = seed["year"], seed["codes"], seed["factor"]
    if name == "compare_areas" and len(codes) < 2:
        raise DataAccessError("Comparison requires at least two confirmed SA2 areas.")
    if name == "get_change_rankings" and len(seed["years"]) < 2:
        raise DataAccessError("Change validation requires two confirmed timeline years.")
    arguments = {
        "get_area_scores": {"area": codes[0], "year": year},
        "compare_areas": {"areas": codes[:2], "year": year, "factors": [factor]},
        "get_area_timeseries": {"area": codes[0], "factor": factor},
        "search_areas": {"year": year, "constraints": {factor: {"min": 40, "max": 80}}, "factors": [factor]},
        "get_top_areas": {"year": year, "factor": factor, "limit": 5},
        "get_change_rankings": {"start_year": seed["years"][0], "end_year": seed["years"][-1],
                                "factor": factor, "direction": "increase", "limit": 5},
        "recommend_areas": {"year": year, "weights": {key: 3 for key in seed["factors"]}, "limit": 5},
        "find_similar_areas": {"area": codes[0], "year": year, "factors": [factor], "limit": 5},
        "get_data_metadata": {},
    }[name]
    result = execute_function(name, arguments)
    json.dumps(result, allow_nan=False)
    assert result.get("status") not in ("ambiguous", "not_found", "methodology_unavailable"), result.get("status")
    if name == "get_area_scores":
        assert result["overall_score"] is None and result["sa2_code"] == codes[0]
    elif name == "compare_areas":
        assert [row["sa2_code"] for row in result["areas"]] == codes[:2]
        assert all("data_quality" in row for row in result["areas"])
    elif name == "get_area_timeseries":
        years = [row["year"] for row in result["series"]]
        assert years == sorted(set(years))
        assert all("data_quality" in row for row in result["series"])
    elif name == "search_areas":
        assert all(40 <= row["factors"][factor]["position"] <= 80 for row in result["matches"])
    elif name == "get_top_areas":
        values = [row["factors"][factor]["position"] for row in result["areas"]]
        assert values == sorted(values, reverse=True) and len(values) <= 5
    elif name == "get_change_rankings":
        assert all(row["delta"] == row["end_position"] - row["start_position"] and row["delta"] > 0 for row in result["areas"])
    elif name == "recommend_areas":
        assert result["methodology"]["semantics"] == "user_weighted_position_score"
        assert all(0 <= row["recommendation_score"] <= 100 and "data_quality" in row for row in result["recommendations"])
    elif name == "find_similar_areas":
        assert all(row["sa2_code"] != codes[0] and row["distance"] >= 0 for row in result["similar_areas"])
    elif name == "get_data_metadata":
        assert year in result["available_years"] and result["factor_definitions"]
    return {"function": name, "arguments": arguments, "result": result}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-on-ec2", action="store_true")
    parser.add_argument("--tool", choices=[*DATA_TOOLS, "all"], default="all")
    args = parser.parse_args()
    if not args.run_on_ec2:
        parser.error("This live read-only test requires --run-on-ec2. Run offline unit tests on your laptop.")
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    import django
    django.setup()
    from .repository import DataAccessError, DataIntegrityError
    try:
        seed = inputs()
        for name in DATA_TOOLS if args.tool == "all" else [args.tool]:
            print(json.dumps(run_tool(name, seed), indent=2, allow_nan=False))
            print(f"PASS: {name}")
    except (DataAccessError, DataIntegrityError, ValueError, AssertionError) as exc:
        print(f"FAIL: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
