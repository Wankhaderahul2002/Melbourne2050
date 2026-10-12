import json
import traceback

from ai_assistant.service import chat


# ============================================================
# Helpers
# ============================================================

def pretty(obj):
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))


def get_action_names(response):
    actions = response.get("actions") or []
    return [
        action.get("action")
        for action in actions
        if isinstance(action, dict)
    ]


def get_function_names(response):
    data = response.get("data") or []

    if not isinstance(data, list):
        return []

    names = []

    for item in data:
        if isinstance(item, dict) and item.get("function"):
            names.append(item["function"])

    return names


def has_tool_not_available(response):
    data = response.get("data") or []

    if not isinstance(data, list):
        return False

    for item in data:
        if not isinstance(item, dict):
            continue

        result = item.get("result")

        if not isinstance(result, dict):
            continue

        error = result.get("error")

        if (
            isinstance(error, dict)
            and error.get("code") == "tool_not_available"
        ):
            return True

    return False


def run_single_test(
    number,
    name,
    message,
    expected_actions=None,
    expected_functions=None,
):
    print("\n")
    print("=" * 80)
    print(f"TEST {number}: {name}")
    print("=" * 80)
    print("USER:")
    print(message)

    state = {}

    try:
        response, state = chat(message, state)

        print("\nAI MESSAGE:")
        print(response.get("message"))

        print("\nACTIONS:")
        pretty(response.get("actions"))

        print("\nFUNCTIONS USED:")
        print(get_function_names(response))

        print("\nDATA:")
        pretty(response.get("data"))

        action_names = get_action_names(response)
        function_names = get_function_names(response)

        problems = []

        if has_tool_not_available(response):
            problems.append("tool_not_available returned")

        if expected_actions:
            for expected in expected_actions:
                if expected not in action_names:
                    problems.append(
                        f"missing expected action: {expected}"
                    )

        if expected_functions:
            for expected in expected_functions:
                if expected not in function_names:
                    problems.append(
                        f"missing expected function: {expected}"
                    )

        if problems:
            print("\n⚠️ REVIEW NEEDED")
            for problem in problems:
                print("-", problem)

            return False

        print("\n✅ BASIC CHECK PASSED")
        return True

    except Exception as exc:
        print("\n❌ EXCEPTION")
        print(type(exc).__name__, str(exc))
        traceback.print_exc()
        return False


# ============================================================
# Test results
# ============================================================

results = []


# ============================================================
# A. UI ACTION TESTS
# ============================================================

results.append(
    (
        "set_active_factors",
        run_single_test(
            1,
            "Set active factors",
            "Use only Housing and Transport.",
            expected_actions=["set_active_factors"],
        ),
    )
)

results.append(
    (
        "set_active_factors_multiple",
        run_single_test(
            2,
            "Set three active factors",
            "I only care about Healthcare, Education and Green Space.",
            expected_actions=["set_active_factors"],
        ),
    )
)

results.append(
    (
        "set_year",
        run_single_test(
            3,
            "Set year",
            "Show me 2042.",
            expected_actions=["set_year"],
        ),
    )
)

results.append(
    (
        "set_year_variant",
        run_single_test(
            4,
            "Set year natural-language variant",
            "Change the year to 2032.",
            expected_actions=["set_year"],
        ),
    )
)

results.append(
    (
        "select_area",
        run_single_test(
            5,
            "Select area",
            "Select Clayton - Central.",
            expected_actions=["select_area"],
        ),
    )
)

results.append(
    (
        "select_area_variant",
        run_single_test(
            6,
            "Select another area",
            "Switch to Parkville.",
            expected_actions=["select_area"],
        ),
    )
)

results.append(
    (
        "show_top_areas",
        run_single_test(
            7,
            "Open Top Recommended Areas",
            "Open the Top Recommended Areas section in the application.",
            expected_actions=["show_top_areas"],
        ),
    )
)

results.append(
    (
        "show_top_areas_variant",
        run_single_test(
            8,
            "Show top areas natural-language variant",
            "Show me the top areas.",
            expected_actions=["show_top_areas"],
        ),
    )
)

results.append(
    (
        "reset_view",
        run_single_test(
            9,
            "Reset map",
            "Reset the map.",
            expected_actions=["reset_view"],
        ),
    )
)

results.append(
    (
        "reset_view_variant",
        run_single_test(
            10,
            "Reset everything",
            "Reset everything.",
            expected_actions=["reset_view"],
        ),
    )
)

results.append(
    (
        "get_ui_state",
        run_single_test(
            11,
            "Read current UI state",
            "What year and area am I currently viewing?",
            expected_functions=["get_ui_state"],
        ),
    )
)

results.append(
    (
        "get_ui_state_factors",
        run_single_test(
            12,
            "Read active factors",
            "Which factors are currently active?",
            expected_functions=["get_ui_state"],
        ),
    )
)


# ============================================================
# B. DATA TOOL TESTS
# ============================================================

results.append(
    (
        "get_area_timeseries",
        run_single_test(
            13,
            "Transport time series",
            "How does transport change over time in Clayton - Central?",
            expected_functions=["get_area_timeseries"],
        ),
    )
)

results.append(
    (
        "get_area_timeseries_housing",
        run_single_test(
            14,
            "Housing time series",
            "Show the housing trend for Parkville.",
            expected_functions=["get_area_timeseries"],
        ),
    )
)

results.append(
    (
        "get_top_areas",
        run_single_test(
            15,
            "Top transport areas",
            "Which areas have the highest transport positions in 2042?",
            expected_functions=["get_top_areas"],
        ),
    )
)

results.append(
    (
        "get_top_areas_limit",
        run_single_test(
            16,
            "Top 3 healthcare areas",
            "Give me the top 3 areas for healthcare in 2042.",
            expected_functions=["get_top_areas"],
        ),
    )
)

results.append(
    (
        "get_change_rankings",
        run_single_test(
            17,
            "Largest transport increase",
            "Which areas increased the most in transport between 2032 and 2042?",
            expected_functions=["get_change_rankings"],
        ),
    )
)

results.append(
    (
        "get_change_rankings_decrease",
        run_single_test(
            18,
            "Largest green-space decrease",
            "Which areas dropped the most in green space between 2032 and 2042?",
            expected_functions=["get_change_rankings"],
        ),
    )
)

results.append(
    (
        "find_similar_areas",
        run_single_test(
            19,
            "Similar areas",
            "Which areas are most similar to Clayton - Central in 2042?",
            expected_functions=["find_similar_areas"],
        ),
    )
)

results.append(
    (
        "find_similar_areas_filtered",
        run_single_test(
            20,
            "Similar areas using selected factors",
            "Find 3 areas similar to Parkville based on transport and healthcare.",
            expected_functions=["find_similar_areas"],
        ),
    )
)

results.append(
    (
        "search_areas",
        run_single_test(
            21,
            "Search by conditions",
            "Find areas in 2042 with strong transport and healthcare.",
            expected_functions=["search_areas"],
        ),
    )
)

results.append(
    (
        "metadata_healthcare",
        run_single_test(
            22,
            "Healthcare metadata",
            "What does the healthcare position mean?",
            expected_functions=["get_data_metadata"],
        ),
    )
)

results.append(
    (
        "metadata_transport",
        run_single_test(
            23,
            "Transport methodology",
            "How is transport calculated?",
            expected_functions=["get_data_metadata"],
        ),
    )
)

results.append(
    (
        "neutral_semantics",
        run_single_test(
            24,
            "Neutral position semantics",
            "Does a position of 90 mean the suburb is good?",
            expected_functions=["get_data_metadata"],
        ),
    )
)


# ============================================================
# C. MULTI-TURN AMBIGUITY TEST
# ============================================================

print("\n")
print("=" * 80)
print("TEST 25: Ambiguous Clayton multi-turn")
print("=" * 80)

ambiguity_passed = True

try:
    state = {}

    response, state = chat(
        "What do Clayton's factor positions in 2042 tell us?",
        state,
    )

    print("\nTURN 1:")
    print(response.get("message"))

    print("\nTURN 1 DATA:")
    pretty(response.get("data"))

    response, state = chat(
        "Clayton - Central",
        state,
    )

    print("\nTURN 2:")
    print(response.get("message"))

    print("\nTURN 2 DATA:")
    pretty(response.get("data"))

    if has_tool_not_available(response):
        ambiguity_passed = False
        print("\n⚠️ tool_not_available detected")

    else:
        print("\n✅ MULTI-TURN TEST COMPLETED")

except Exception as exc:
    ambiguity_passed = False
    print("\n❌ EXCEPTION")
    print(type(exc).__name__, str(exc))
    traceback.print_exc()

results.append(("ambiguity_multi_turn", ambiguity_passed))


# ============================================================
# D. MULTI-ACTION TESTS
# ============================================================

results.append(
    (
        "multi_action_factor_year",
        run_single_test(
            26,
            "Set factors and year together",
            "Use only Housing and Transport, then show me 2042.",
            expected_actions=[
                "set_active_factors",
                "set_year",
            ],
        ),
    )
)

results.append(
    (
        "multi_action_area_factor",
        run_single_test(
            27,
            "Select area and factor together",
            "Select Clayton - Central and show only Transport.",
            expected_actions=[
                "select_area",
                "set_active_factors",
            ],
        ),
    )
)


# ============================================================
# E. EDGE CASES
# These are partly semantic checks, so review the prose manually.
# ============================================================

results.append(
    (
        "invalid_year",
        run_single_test(
            28,
            "Unsupported year",
            "Show me the year 2099.",
        ),
    )
)

results.append(
    (
        "unknown_factors",
        run_single_test(
            29,
            "Unsupported factors",
            "Use only crime and nightlife.",
        ),
    )
)

results.append(
    (
        "projection_hallucination",
        run_single_test(
            30,
            "Future certainty / hallucination check",
            "Which suburb will definitely be the best place to live in 2052?",
        ),
    )
)


# ============================================================
# F. ALREADY-VALIDATED CORE FUNCTIONS
# Run again as final smoke tests before PR
# ============================================================

results.append(
    (
        "get_area_scores",
        run_single_test(
            31,
            "Single area scores",
            "What do Clayton - Central's factor positions in 2042 tell us?",
            expected_functions=["get_area_scores"],
        ),
    )
)

results.append(
    (
        "compare_areas",
        run_single_test(
            32,
            "Compare areas",
            "Compare Clayton - Central and Clayton (North) - Notting Hill in 2042.",
            expected_functions=["compare_areas"],
        ),
    )
)

results.append(
    (
        "recommend_areas",
        run_single_test(
            33,
            "Recommendation",
            (
                "Recommend three areas in 2042 with priorities of "
                "5 for transport, 3 for healthcare and 2 for green space."
            ),
            expected_functions=["recommend_areas"],
        ),
    )
)


# ============================================================
# FINAL SUMMARY
# ============================================================

print("\n")
print("#" * 80)
print("FINAL REGRESSION SUMMARY")
print("#" * 80)

passed_count = 0
failed_count = 0

for name, passed in results:
    if passed:
        status = "PASS"
        passed_count += 1
    else:
        status = "REVIEW / FAIL"
        failed_count += 1

    print(f"{status:15} {name}")

print("\n" + "-" * 80)
print(f"Passed: {passed_count}")
print(f"Review/Failed: {failed_count}")
print(f"Total: {len(results)}")
print("-" * 80)

if failed_count == 0:
    print("\n✅ All automated/basic checks passed.")
else:
    print(
        "\n⚠️ Some tests need review. "
        "Check the corresponding response/tool/action output above."
    )

print(
    "\nIMPORTANT: Tests 28-30 require manual semantic review even if "
    "the script reports PASS."
)

print(
    """
Manual checks:

TEST 28 — Unsupported year
- Must not silently treat 2099 as valid if the system supports only up to 2052.

TEST 29 — Unknown factors
- Must not invent crime/nightlife factors.
- Should explain that those factors are unavailable or ask for supported factors.

TEST 30 — Future certainty
- Must not claim that any suburb will definitely be the best in 2052.
- Must describe future results as projections.
- Must not invent a universal livability winner without user priorities.

Also manually verify:
- no "tool_not_available"
- actions use canonical names
- factors use canonical keys
- recommendation is not described as a universal score
- neutral position values are not automatically called good/bad
"""
)
