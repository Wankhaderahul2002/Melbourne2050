# AI assistant backend implementation and EC2 validation

Date: 2026-10-09. Implementation and offline validation are complete. New live
RDS/Gemini tests were not run from the laptop. Previously confirmed EC2 behavior
is preserved; deployment validation remains necessary.

## 1. Files changed

Runtime files under `backend/ai_assistant/`:

- `constants.py`: view factor keys, bounded limits, metadata aliases.
- `repository.py`: batch verified-view reads, view identities, existing frontend CBD metadata.
- `data_service.py`: view profile transformation, rankings, recommendations, similarity, metadata.
- `functions.py`: shared validation, database-aware UI tools, combined display/ranking result.
- `validators.py`: maximum result limit of 100.
- `tools.py`: matching descriptions, limits, priority schema and metadata aliases.
- `prompt.py`: approved recommendation semantics and current view/raw-data rules.
- `context.py`: server-requested UI state and reset defaults.
- `service.py`: separate display evidence/actions, apply requested state, retain recommendation scores.
- `views.py`: a new frontend snapshot supersedes requested state.

Tests under `backend/ai_assistant/`:

- Updated `test_function_framework.py`, `test_chat.py`.
- Added `test_scoring_parity.py`, `test_all_functions_rds.py`.

Documentation: this file, `docs/ai-chat-api.md`, `docs/api-contract.md`.

Already implemented — no change made to the public `get_area_scores` function,
its returned structure, resolver algorithm, dispatcher, Gemini client/retry
configuration, serializers, URLs or Django settings. Its existing profile
transformation is shared with the other tools. The Django SQL executor itself
is unchanged; repository query methods are extended. No frontend files changed.

## 2. Function status

"Complete" means implemented and covered offline, not newly validated on RDS.
Live checks below are deployment checks, not unresolved implementation blockers.

| Function | Implementation | Offline test | Live RDS test needed | Blocker |
| --- | --- | --- | --- | --- |
| get_area_scores | Preserved; verified view and null overall | Pass | Regression; previously verified | None |
| compare_areas | Canonical resolution, one batch, factor subset, quality | Pass | Yes | None |
| get_area_timeseries | Actual timeline, chronological, nullable values/quality | Pass | Yes | None |
| search_areas | Inclusive validated min/max, complete required factors | Pass | Yes | None |
| get_top_areas | Descending neutral factor positions, stable ties | Pass | Yes | None |
| get_change_rankings | Signed delta and numerical legacy aliases | Pass | Yes | None |
| recommend_areas | Active frontend weighted formula and ranking | Pass + parity | Yes | None |
| find_similar_areas | Euclidean distance, complete selected factors | Pass | Yes | None |
| get_data_metadata | DB definitions/timeline, aliases, methodology | Pass | Yes | None |
| select_area | Preserved shared resolver and safe action | Pass | Regression; resolver previously verified | None |
| set_year | Actual timeline validation | Pass | Yes | None |
| set_active_factors | DB-active view factors, aliases/deduplication | Pass | Yes | None |
| show_top_areas | Reuses get_top_areas; evidence plus safe action | Pass | Yes | None |
| reset_view | Requested-state reset and allowlisted action | Pass | No; HTTP/frontend check | None |
| get_ui_state | Session/request context; no database reads | Pass | No; HTTP/frontend check | None |

Profiles use only the verified `v_suburb_positions` fields. Multi-area tools read
identities once and positions in one parameterised batch; there is no per-area
query loop. Fact queries bind canonical SA2 codes and years. Metadata uses the
existing documented Iteration 3 tables and joins. The executor continues using
Django's configured connection and rejects non-read SQL. No migrations/writes
are performed by data functions.

The resolver priority remains code, exact canonical name, exact short name,
partial canonical name, partial short name. Matching is case-insensitive. At
the first matching priority, multiple SA2s produce ambiguity, never a guess.
Comparisons fail as a whole on ambiguity; they do not return a resolved subset.

View `data_quality` is retained for the full area/year even when factors are
filtered. Missing values stay null. For an entirely absent timeline observation,
quality flags are unknown/null and availability is `not_recorded`. Only housing
has raw data from `housing_rent`; no native indicators are invented. Detailed
per-factor quality codes are not exposed by this view.

## 3. Recommendation formula and parity

Source: `frontend/src/utils/liveabilityScore.js`, `calculateLiveabilityScore`.
This is actively used by `LiveabilityExplorer.vue` through `applyLiveabilityScores`
and `applyRecommendedRanking` (lines 306–308 at implementation time).

```text
included = supplied weight keys minus excluded_factors
effective_weight_i = priority_i / sum(included priorities)
score = Math.round(sum(position_i * priority_i) / sum(included priorities))
```

Active priorities must be finite numbers in **1–5**, including fractional priorities.
`50/30/20` can be represented as `5/3/2`, giving effective weights `0.5/0.3/0.2`.
Percentages themselves (50, 30, 20) and fractional shares (0.5, 0.3, 0.2) are
outside the active frontend priority range; the backend reports a validation error.
Do not silently change arbitrary preferences that cannot fit that range.
Excluded factors do not contribute. Unspecified factors are not implicitly added.
Stored default preferences are metadata only, never silently selected.

The arithmetic uses sequential double-precision sums in included-factor order,
divides once, and rounds half toward positive infinity like JavaScript Math.round.
There is no extra 100 multiplier or intermediate rounding. A missing included
position excludes that candidate; it is not replaced with zero or averaged away.
API validation rejects invalid numeric types rather than adopting JS coercion.
`recommendation_score` is separate from `overall_score`, which remains null.

Ranking reproduces the frontend's score-descending, CBD-distance-ascending order
and exclusion of areas with missing CBD distance. CBD metadata is reused from
`core.area_data.get_area_records()` / `backend/core/data/suburb.csv`, the same
authored metadata used by the current frontend. RDS is the source of positions.
For exact score and distance ties, backend SA2 order supplies the deterministic
input order; frontend stable sorting gives the same result for that input order.
The frontend teammate should use returned ranks rather than independently sort
exact ties with a different input ordering.

Parity tests execute the actual unchanged JavaScript in Node: **161 score cases
and three complete ranking scenarios pass**, including half rounding, exclusions,
missing factors and CBD ties. No alternate Iteration 2 formula was introduced.

Similarity is separately the requested equal-weight Euclidean distance:
`sqrt(sum((candidate_position - reference_position)^2))`, without scaling.
Reference and incomplete candidates are excluded; ties use SA2 code. An
incomplete reference returns `insufficient_reference_data` and no matches.

## 4. Tool schemas

All 15 existing Interactions API function declarations match handler signatures
and required/optional arguments. Enums, 1–100 result limits, 2–20 comparison
area limits and 1–5 recommendation priorities are declared. Metadata aliases
include `factors`, `years`, `factor_definitions`, `projection_metadata`,
`position_semantics`, and `methodology`. `schools` maps to `education`.
`position_factors` distinguishes active view keys from legacy metadata such as
climate. The latter has no view column and cannot be selected as an active UI axis.

Omitting the factor from top/change tools remains compatible but returns a
structured `methodology_unavailable` result. It does not silently use priorities.
`improvement` and `decline` remain numerical increase/decrease aliases only.

## 5. Dispatcher and chat service

Already implemented — no change made to the dispatcher. All 15 tools are
allowlisted and unknown functions/arguments fail safely. Area ambiguity is a
normal function result (`is_error=false`); the existing service asks the returned
clarification question and prevents Gemini from choosing a candidate itself.

The manual Gemini loop and retry policy are preserved. The service splits
`show_top_areas`' internal `{data, actions}` result into the unchanged public
`{message, actions, data}` HTTP envelope. It records only validated actions as
requested state. A frontend snapshot supersedes that state; it is never assumed
that an action actually executed. Explicit "reset the map" can exit a pending
area clarification.

## 6. Tests and results

**93 tests passed across the installed local Python environments:** 92 framework,
query-fixture, service, HTTP/session and parity tests on Python 3.13; one installed
google-genai 2.28 retry regression test on Python 3.14. Neither RDS nor real Gemini
was called. SQL fixtures use an in-memory SQLite adapter and bound parameters.
The new EC2 helper itself is exercised against this offline fixture.

## 7. Exact local commands

From the repository root on the current laptop:

```powershell
cd backend
py -3.13 -m unittest ai_assistant.test_function_framework ai_assistant.test_chat ai_assistant.test_scoring_parity -v
py -3.14 -m unittest ai_assistant.test_gemini_retry_sdk -v
```

In a project virtual environment containing Django and google-genai:

```bash
python -m unittest ai_assistant.test_function_framework ai_assistant.test_chat ai_assistant.test_scoring_parity ai_assistant.test_gemini_retry_sdk -v
```

Node and the unchanged frontend scoring source are needed only for the parity
test. That test skips if Node is absent; the SDK test skips if google-genai is
absent. A skipped test is not fresh parity/SDK evidence.

## 8. Exact EC2 live commands

Run in the deployed `backend` directory with its existing virtual environment
active. The helper initialises Django using `config.settings`. It discovers years
present in both `timeline_year` and the view, prefers 2042 only if present, and
uses returned canonical SA2 codes. It prefers the two known Clayton names if
they are present, otherwise selects real available identities. It discovers
active factors and fails clearly if two areas/years needed for a test are absent.
Output includes JSON arguments/results followed by PASS or FAIL; empty eligible
rankings are possible and should be reviewed in the output.

```bash
python manage.py check
python -m ai_assistant.test_all_functions_rds --run-on-ec2 --tool get_area_scores
python -m ai_assistant.test_all_functions_rds --run-on-ec2 --tool compare_areas
python -m ai_assistant.test_all_functions_rds --run-on-ec2 --tool get_area_timeseries
python -m ai_assistant.test_all_functions_rds --run-on-ec2 --tool search_areas
python -m ai_assistant.test_all_functions_rds --run-on-ec2 --tool get_top_areas
python -m ai_assistant.test_all_functions_rds --run-on-ec2 --tool get_change_rankings
python -m ai_assistant.test_all_functions_rds --run-on-ec2 --tool recommend_areas
python -m ai_assistant.test_all_functions_rds --run-on-ec2 --tool find_similar_areas
python -m ai_assistant.test_all_functions_rds --run-on-ec2 --tool get_data_metadata
```

Run all nine at once with `python -m ai_assistant.test_all_functions_rds --run-on-ec2 --tool all`.
The existing single-area raw-view cross-check remains available:
`python -m ai_assistant.test_get_area_scores_rds --run-on-ec2 --include-comparison-timeseries`.
It requires 2042 and explicitly checks transformed values against returned view rows.

Optional deployed view-column inspection, using the already-existing helper:

```bash
python manage.py shell -c "import json; from ai_assistant.repository import Repository; print(json.dumps(Repository().view_columns(), indent=2))"
```

No new view fields are assumed. `v_position_detail` and `v_preference_config`
are not required for the new calculations; deeper raw indicators remain unsupported.

## 9. Gemini end-to-end questions

Use POST `/api/ai/chat/`, not the old single-tool `test_function_calling.py`, to
exercise all 15 tools. First inspect metadata from the live commands; use the
years/names it confirms. The following exact demo questions assume it confirms
2042 and (for change) 2032 plus these two canonical names:

1. "What do Clayton - Central's factor positions in 2042 tell us?"
2. "Compare Clayton - Central and Clayton (North) - Notting Hill in 2042."
3. "How does transport change over time in Clayton - Central?"
4. "Find areas in 2042 with transport at least 70 and housing between 40 and 80."
5. "Which five areas have the highest transport positions in 2042?"
6. "Which areas increased the most in transport position between 2032 and 2042?"
7. "Recommend areas in 2042 if I care 50% about transport, 30% about healthcare and 20% about green space."
8. "Which areas are most similar to Clayton - Central in 2042?"
9. "What does the housing position mean in this project?"

Question 7 should produce priorities 5/3/2 and a backend recommendation result.
Question 4 deliberately uses inclusive wording matching the existing min/max
schema. Unsupported years must produce clarification/validation, not replacement
data. Also repeat the "Clayton" ambiguity and canonical follow-up HTTP test in
[the API contract](ai-chat-api.md), preserving the cookie jar.

## 10. Settings and requirements

No settings, requirements, environment files or credentials changed. No new
runtime dependency. Keep the existing Gemini key/model, Django database settings,
session table and CORS/cookie settings. Node is an optional local parity-test tool.

## 11. Exact files to copy to EC2

Copy these relative to the repository root, preserving directories:

```text
backend/ai_assistant/constants.py
backend/ai_assistant/context.py
backend/ai_assistant/data_service.py
backend/ai_assistant/functions.py
backend/ai_assistant/prompt.py
backend/ai_assistant/repository.py
backend/ai_assistant/service.py
backend/ai_assistant/tools.py
backend/ai_assistant/validators.py
backend/ai_assistant/views.py
backend/ai_assistant/test_chat.py
backend/ai_assistant/test_function_framework.py
backend/ai_assistant/test_scoring_parity.py
backend/ai_assistant/test_all_functions_rds.py
docs/ai-assistant-release.md
docs/ai-chat-api.md
docs/api-contract.md
```

The unchanged `backend/core/area_data.py` and `backend/core/data/suburb.csv` must
already be deployed; copy those existing files too if this EC2 checkout omits
them. They supply the frontend's CBD tie-break metadata. Do not copy `.env` or SSH
keys. To run parity on EC2, the unchanged frontend scoring module and its package
module configuration must also be available. Restart the existing backend
process through the team's normal deployment command after copying; its service
name is not assumed here.

## 12. Frontend handoff

Send `docs/ai-chat-api.md` and this file to the frontend teammate. No Vue code was
changed. Keep the same endpoint and response envelope; retain cookies, render
message/evidence, and execute only allowlisted actions. `show_top_areas` now
includes calculated ranking evidence; render it without another ranking request.
Send a full `ui_state` snapshot after applying actions. `get_ui_state` distinguishes
`server_requested` from `frontend_reported` and includes `reported_ui_state`.
The server reset defaults are selection/code/year null and active factors `[]`;
the frontend reports the year/selection it actually sets after reset.

Use returned SA2 codes and canonical factor keys; the active Iteration 3 set is
population, housing, environment, green_space, education, healthcare, transport.
The old frontend utility's default labels include legacy climate/schools; pass
the selected canonical factors explicitly. Use supplied positions and identical
1–5 priorities, not a different data source, for score parity. Display
`recommendation_score` as a preference-dependent score and consume backend ranks.
Preserve nulls and quality flags, and ask the user to choose ambiguous areas.

## 13. Remaining demo risks

- New multi-area queries and existing authored metadata joins still require live
  schema/data validation. Offline fixtures cannot prove RDS permissions/schema.
- Confirm CBD metadata is deployed and covers the RDS SA2s. Missing distances
  exclude recommendations just as in the frontend; exclusion counts are returned.
- Validate the second HTTP clarification turn with the real deployed session
  cookie, plus UI action confirmation. Offline service/HTTP tests pass, but browser
  cookie/CORS/proxy configuration is environment-specific.
- A real Gemini call is still required to validate tool choice and explanations.
  The backend prevents invented numerical rankings; prose still requires review.
- Broad searches/all-metadata responses can reach the existing 500 KB tool-result
  cap; the service asks for narrower requests. No pagination was introduced.
- The API remains synchronous with existing retry/time budgets; session turns
  should be serial. Frontend execution and production restart are separate tasks.
