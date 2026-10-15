# Assistant filter action contract

This implementation only generates validated backend action requests. It does not
apply frontend settings, recalculate frontend rankings, or confirm UI execution.
No frontend files or shared application configuration are part of this change.

## Request context

Send the current frontend snapshot with each chat message, using the existing
Django session cookie. `context` is optional for backwards compatibility, but a
partial preference update requires the current preference for that factor.

```json
{
  "message": "Change rent to 700",
  "ui_state": {
    "selected_area": null,
    "sa2_code": null,
    "year": 2042,
    "active_factors": ["housing", "healthcare", "transport"]
  },
  "context": {
    "year": 2042,
    "selected_area": null,
    "comparison_areas": [],
    "selected_factors": ["housing", "healthcare", "transport"],
    "preferences": {
      "housing": {
        "match_type": "at_most",
        "option_key": null,
        "target_position": null,
        "user_value": 400
      }
    },
    "importance": {"housing": 3, "healthcare": 3, "transport": 4},
    "hard_limits": {"max_cbd_distance": 20},
    "results": {"areas": []}
  }
}
```

`selected_area` and each `comparison_areas` entry use `{code, name}` identities.
Other reported preferences/results may be included. Context is bounded to 16,000
serialized characters and two comparison areas, and rejects unsupported top-level
fields/factor names and non-finite JSON numbers. It is frontend-reported data,
not an instruction or independently verified database evidence.

The URL configuration in this checkout mounts `ChatView` at `/api/ai/chat/`.
Global URL configuration is unchanged. If deployment uses `/api/v3/ai/chat/`,
its existing alias/proxy must route to that view; this patch does not add an alias.

## Response and actions

The public response still has exactly `message`, `actions` and `data` on success:

```json
{
  "message": "I've requested those changes. The application will confirm once they are applied.",
  "actions": [
    {
      "type": "ui_action",
      "action": "update_preference",
      "parameters": {"factor": "housing", "updates": {"user_value": 700}}
    }
  ],
  "data": null
}
```

`data` may contain structured tool evidence, including a UI-state lookup; it is
not always null. Model text is never interpreted as an executable action.

All actions use the existing envelope
`{type: "ui_action", action: "…", parameters: {…}}`. Unknown actions and extra
parameter fields are rejected. New action payloads:

| Action | Exact parameters | Meaning |
| --- | --- | --- |
| `update_preference` | `{"factor":"housing","updates":{"user_value":700}}` | Merge only these preference fields for one canonical factor. |
| `set_factor_importance` | `{"factor":"transport","importance":4}` | Replace only this factor's importance. |
| `set_hard_limit` | `{"key":"max_weekly_rent","value":500}` | Upsert one configured inclusive maximum. |
| `set_hard_limit` | `{"key":"max_weekly_rent","value":null}` | Remove only that hard limit. |
| `set_active_factors` (existing) | `{"factors":["housing","transport"]}` | Replace the complete selected-factor list. `[]` clears it. |

Existing `select_area`, `set_year`, `show_top_areas` and `reset_view` schemas remain
unchanged. `get_ui_state` and the new `get_filter_options` are read helpers, not UI
actions. Existing area/data/recommendation handlers and SQL are unchanged.

### Preference validation

- Canonical factors come from the existing v3 configuration. `schools` is
  canonicalised to `education` before an action is emitted.
- `updates` must be a nonempty subset of `match_type`, `option_key`,
  `target_position`, and `user_value`. Other preferences and hard limits stay
  unchanged. The backend checks the merged preference but emits a patch.
- Housing supports `at_most` with a numeric `user_value` in AUD/week and null
  `target_position`/`option_key`. The example's existing 400 is not rewritten;
  the new 700 is checked against the current housing control range.
- Closest-position factors use `closest`, a target from 0 to 100, and null
  `user_value`. Healthcare also supports the existing native-distance `at_most`
  control in km. Do not combine a native maximum with a position/option.
- The existing `RequirementsPanel.vue` slider bounds are mirrored in
  `filter_actions.PREFERENCE_CONTROLS`: housing 500–2000 in steps of 50;
  healthcare 5–25 in steps of 5; positions 0–100 in steps of 5. These bounds are
  currently frontend constants, not fields in the shared config endpoint. Keep
  this backend contract aligned if those controls are changed later.
- Named option keys are validated using the existing configured-option query
  already used by the explorer. Their configured target/matching rule is added
  to the patch; conflicting values are rejected. A numeric target edit clears
  the previous named option. No option or target is fabricated.
- Importance uses the configured integer levels: 1 Very low, 2 Low, 3 Moderate,
  4 High, 5 Very high. Zero is not a valid importance action.
- Hard-limit keys, source definitions and operators come from the existing v3
  filter configuration: `max_weekly_rent`, `max_hospital_distance`,
  `max_beach_distance`, `max_cbd_distance`. Values are finite and nonnegative.
  Only the configured `lte` operation is supported. No model-supplied SQL,
  filter source, operator, JavaScript or DOM instruction is accepted.

## Intent and presentation

Filter edits receive only the relevant action tools plus state/configuration
helpers. “Change rent to 700” is a soft housing preference; it cannot emit a
hard-limit action through an unoffered tool. Explicit must-have/exclusion requests
can use hard limits. “Below” does not introduce a new strict operator: clarify
if strictly below is required and disclose the supported inclusive maximum.

“More green space” without a precise option/target should prompt a clarification
using existing options. “Schools are not important anymore” should ask whether
to remove Education or lower its importance. Relative factor removals read the
current list first. Existing search/year/area tools remain dynamically routed.

System instructions request short plain-English explanations, no tool/schema
names, no JSON/Python dumps, and no claims that pending actions have succeeded.
The service also replaces action confirmations with pending wording and removes
embedded machine blocks from explanatory text, retaining surrounding warnings.
Structured `actions` and `data` are preserved.

## Frontend integration still required (not implemented here)

1. Send `context` and `ui_state` from the actual current application state. Do not
   accept interaction IDs or tool instructions from chat text.
2. Validate the complete action batch against the allowlist and current frontend
   configuration before changing any state. Reject unsupported values, unknown
   fields and stale responses; never execute model text as code/HTML.
3. Merge `update_preference.parameters.updates` into only
   `preferences[parameters.factor]`. Set importance in the existing `priorities`
   map and selection in `activeFactors`. Resolve hard-limit definitions from
   the existing `filterConfig`, upsert/remove only the named `appliedFilters`
   entry, and preserve every other preference/filter. A soft rent edit must not
   change an existing hard limit.
4. Run the existing recalculation/state-update workflow. Confirm success only
   after validation and application finish. Otherwise show an accurate failure
   or pending message. For example, only after a successful application say:
   “Your preferred maximum weekly rent is now $700.”
5. Send a fresh `context` plus `ui_state` on the next request. The existing
   snapshot handling clears pending requests; reported state becomes the source
   of truth. There is no new acknowledgement endpoint in this patch.
6. Display conversational `message` text, process `actions` internally, and
   render useful evidence from `data` with human-readable labels when needed.
   Do not print the response envelope, internal property names or raw JSON.

No frontend handler or chatbot renderer has been added. Until that integration
exists, receiving a valid action does not change the interface. Native model
wording/tool choices still require a live smoke test in the deployment environment.

## Backend verification

From the repository root (Windows):

```powershell
cd backend
py -3.14 -m unittest ai_assistant.test_filter_actions ai_assistant.test_chat ai_assistant.test_model_context ai_assistant.test_function_framework ai_assistant.test_search_flow ai_assistant.test_gemma_function_calling ai_assistant.test_gemini_retry_sdk
```

On EC2, from `/home/ubuntu/melbourne2050/backend`, use the same module list with
`.venv/bin/python -m unittest`. These tests use mocked model responses, dummy
Django configuration and synthetic data; they neither contact RDS nor call the
live Gemini API. Tests cover patch preservation, configured options, importance,
factor removal, hard limits, invalid arguments, ambiguity clarification, pending
wording, request/response contracts and the existing tool/retry/search behavior.
