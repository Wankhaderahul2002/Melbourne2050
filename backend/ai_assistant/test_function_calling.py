"""Run manually: python backend/ai_assistant/test_function_calling.py."""

from __future__ import annotations

import argparse
import json
import os
import sys
from unittest.mock import patch

try:
    from google import genai
    # In google-genai 2.28.0, Interactions uses this separate SDK error hierarchy.
    from google.genai._gaos.lib.compat_errors import APIConnectionError, APIError
except ImportError:
    genai = None

    class APIConnectionError(Exception):
        pass

    class APIError(Exception):
        pass

if __package__:
    from .dispatcher import FUNCTION_HANDLERS, execute_function
    from .prompt import SYSTEM_PROMPT
    from .tools import GET_AREA_SCORES_TOOL
    from .validators import validate_non_empty_string, validate_year
    from .repository import DataAccessError, DataIntegrityError
else:
    from dispatcher import FUNCTION_HANDLERS, execute_function
    from prompt import SYSTEM_PROMPT
    from tools import GET_AREA_SCORES_TOOL
    from validators import validate_non_empty_string, validate_year
    from repository import DataAccessError, DataIntegrityError


DEFAULT_MODEL = "gemini-3.5-flash-lite"
USER_QUESTION = "What do Clayton's factor positions in 2042 tell us?"
# This smoke test intentionally exposes only the tool under test.
TOOLS = [GET_AREA_SCORES_TOOL]


# TEST ONLY - REMOVE WHEN REAL DATABASE INTEGRATION IS READY
def test_get_area_scores_stub(area: str, year: int) -> dict:
    """Return a single explicit test fixture, never production or fallback data."""
    validate_non_empty_string(area, "area")
    validate_year(year)
    if area != "Clayton" or year != 2042:
        raise ValueError("The test fixture supports only Clayton in 2042.")
    return {
        "area": area, "sa2_code": None, "year": year, "livability_score": None,
        "value_semantics": "neutral_position",
        "livability_status": "methodology_unavailable",
        "factors": {
            name: {"score": None, "position": score, "indicators": {},
                   "availability": "available", "is_extrapolated": True, "quality_flag": "modelled"}
            for name, score in {
                "housing": 42, "environment": 65, "population": 55,
                "green_space": 70, "healthcare": 74, "education": 68, "transport": 50,
            }.items()
        },
    }


def run_function_calling(client: genai.Client) -> str:
    """Perform the two Gemini requests, with local tool execution in between."""
    print(f"USER QUESTION:\n{USER_QUESTION}\n", flush=True)

    # First turn: let Gemini choose the tool and extract the area/year.
    interaction = client.interactions.create(
        model=os.getenv("GEMINI_MODEL", DEFAULT_MODEL),
        input=USER_QUESTION,
        system_instruction=SYSTEM_PROMPT + "\nThis is a smoke test. Any fixture values are test-only, not project data.",
        tools=TOOLS,
        timeout=60,
    )
    calls = [step for step in (interaction.steps or []) if step.type == "function_call"]
    if not calls:
        print("FUNCTION REQUESTED:\nNone\n")
        raise ValueError("Gemini did not request a function; no data explanation was accepted.")
    if not interaction.id:
        raise ValueError("Gemini returned no interaction ID for the follow-up request.")

    # Execute only registered functions and preserve each call ID in its result.
    results = []
    for call in calls:
        print(f"FUNCTION REQUESTED:\n{call.name}\n")
        print(f"FUNCTION ARGUMENTS:\n{json.dumps(call.arguments, indent=2)}\n")
        if not call.id:
            raise ValueError("Gemini returned a function call without an ID.")
        result = execute_function(call.name, call.arguments)
        print(f"FUNCTION RESULT:\n{json.dumps(result, indent=2)}\n", flush=True)
        results.append({
            "type": "function_result",
            "name": call.name,
            "call_id": call.id,
            "result": [{"type": "text", "text": json.dumps(result)}],
        })

    # The interaction ID retains the original question and model's tool calls.
    # Repeat the instructions because they do not carry over between requests.
    final = client.interactions.create(
        model=os.getenv("GEMINI_MODEL", DEFAULT_MODEL),
        previous_interaction_id=interaction.id,
        input=results,
        system_instruction=SYSTEM_PROMPT + "\n\n"
        "Explain only the returned neutral positions. Do not interpret higher as better. This is an integration smoke test; if "
        "test-stub mode is enabled, the values are a test fixture, not project data. "
        "No underlying causes or calculation weights are provided. "
        "Do not invent explanations such as rent prices, "
        "or claim an exact contribution to the overall score.",
        tools=TOOLS,
        generation_config={"tool_choice": "none"},
        timeout=60,
    )
    if any(step.type == "function_call" for step in (final.steps or [])):
        raise ValueError("Gemini requested another function instead of a final explanation.")
    explanation = final.output_text
    if not explanation or not explanation.strip():
        raise ValueError("Gemini returned no final explanation.")
    print(f"FINAL GEMINI RESPONSE:\n{explanation}")
    return explanation


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--use-test-stub", action="store_true",
        help="Temporarily replace get_area_scores with a test-only fixture for this run.",
    )
    args = parser.parse_args()
    if genai is None:
        print("ERROR: google-genai is not installed in this environment.", file=sys.stderr)
        return 1
    try:
        print("1. Starting test...")

        if __package__:
            from .gemini_client import client
        else:
            from gemini_client import client

        print("2. Gemini client imported successfully.")

        if args.use_test_stub:
            print("TEST ONLY - REMOVE WHEN REAL DATABASE INTEGRATION IS READY")
            # Restore the production registry even if the API or assertion fails.
            with patch.dict(FUNCTION_HANDLERS, {"get_area_scores": test_get_area_scores_stub}):
                result = run_function_calling(client)
        else:
            result = run_function_calling(client)

        print("3. run_function_calling finished.")
        print("Returned:", result)

    except APIConnectionError:
        print(
            "ERROR: Cannot reach Gemini. Check your connection and try again.",
            file=sys.stderr,
        )
        return 1

    except APIError as exc:
        print(
            f"ERROR: Gemini API request failed "
            f"(code {exc.status_code}): {exc.message}",
            file=sys.stderr,
        )
        return 1

    except (ValueError, NotImplementedError, DataAccessError, DataIntegrityError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
