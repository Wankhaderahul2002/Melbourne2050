import json
import traceback

from ai_assistant.service import chat


TESTS = [
    (
        "set_active_factors_multiple",
        "Set the active factors to Healthcare, Education and Green Space only.",
    ),
    (
        "select_area_variant",
        "Switch to Parkville.",
    ),
    (
        "show_top_areas",
        "Open the Top Recommended Areas section in the application.",
    ),
    (
        "show_top_areas_variant",
        "Show me the top areas.",
    ),
    (
        "get_ui_state_factors",
        "Which factors are currently active?",
    ),
    (
        "get_area_timeseries",
        "How does transport change over time in Clayton - Central?",
    ),
    (
        "get_area_timeseries_housing",
        "Show the housing trend for Parkville.",
    ),
    (
        "get_top_areas",
        "Which areas have the highest transport positions in 2042?",
    ),
    (
        "search_areas",
        "Find areas in 2042 with strong transport and healthcare.",
    ),
    (
        "neutral_semantics",
        "Does a position of 90 mean the suburb is good?",
    ),
]


def pretty(value):
    return json.dumps(
        value,
        ensure_ascii=False,
        indent=2,
        default=str,
    )


for number, (name, message) in enumerate(TESTS, start=1):

    print("\n")
    print("=" * 100)
    print(f"{number}. {name}")
    print("=" * 100)

    print("\nUSER:")
    print(message)

    state = {}

    try:
        response, state = chat(message, state)

        print("\nMESSAGE:")
        print(response.get("message"))

        print("\nACTIONS:")
        print(pretty(response.get("actions")))

        print("\nDATA:")
        print(pretty(response.get("data")))

        print("\nSTATE:")
        print(pretty(state))

        # Explicitly identify function/tool errors
        data = response.get("data") or []

        if isinstance(data, list):
            for item in data:

                if not isinstance(item, dict):
                    continue

                function_name = item.get("function")
                result = item.get("result")

                if function_name:
                    print(f"\nFUNCTION CALLED: {function_name}")

                if isinstance(result, dict):
                    error = result.get("error")

                    if error:
                        print("\n⚠️ TOOL ERROR:")
                        print(pretty(error))

    except Exception as exc:

        print("\n❌ EXCEPTION")
        print(type(exc).__name__, str(exc))
        traceback.print_exc()

