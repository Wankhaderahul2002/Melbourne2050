# AI chat: frontend integration contract

Backend endpoint: **POST `/api/ai/chat/`**, `Content-Type: application/json`.
The Vue team owns rendering, loading states, map updates and action execution.
This document describes the implemented backend contract; no Vue changes are included.

## Request and response

```json
{"message": "What do Clayton's factor positions in 2042 tell us?"}
```

`message` is a nonblank string, maximum 4,000 characters. Unknown fields are
rejected, including Gemini interaction IDs. Optional fields:

- `reset_context`: boolean, default false; starts a new conversation. It does
  not reset the map (that is the separate `reset_view` action).
- `ui_state`: a full snapshot of frontend-reported state. Optional fields are
  `selected_area` (string/null), `sa2_code` (nine-digit string/null),
  `year` (integer 2026–2052/null), `active_factors` (array/null). Omitted fields
  are unknown. A new snapshot clears pending action acknowledgements in context.

Example response (illustrative candidates; actual names/codes come from RDS):

```json
{
  "message": "I found several Melbourne 2050 areas matching Clayton. Which area do you mean?",
  "actions": [],
  "data": [
    {"function": "get_area_scores", "result": {
      "status": "ambiguous", "query": "Clayton",
      "matches": [
        {"area": "Clayton - Central", "sa2_code": "000000001"},
        {"area": "Clayton South", "sa2_code": "000000002"}
      ],
      "message": "Please choose a returned canonical area or SA2 code."
    }}
  ]
}
```

Every response includes `message` (string), `actions` (array), and `data`
(normally null or an array of `{function, result}` evidence). Errors additionally
include `error: {code, ...}`. A tool-level data failure can be HTTP 200 with
`data[].result.error`; show the explanation and do not invent missing data.
An ambiguity is HTTP 200, not an internal error. Display its returned candidates.
Send the selected canonical name or SA2 code as the next `message`.
The backend resumes the original request/year; an unqualified "yes" repeats the
clarification. Send `reset_context: true` to abandon a pending clarification.

## Session and browser requirements

- Send cookies on every call: Fetch `credentials: "include"` or Axios
  `withCredentials: true`. Keep the same browser session for follow-ups.
- The backend retains state under Django session key `ai_assistant` (existing
  key preserved), with a one-hour expiry refreshed on chat requests. The default
  database session backend requires the existing `django_session` table.
- Never send or manage Gemini interaction IDs. No frontend Gemini key is needed.
- Send one message at a time per session; simultaneous turns can overwrite
  conversation state. Render `message` as text or sanitised Markdown, never HTML/code.
- Same-origin hosting is simplest. For different origins, the exact frontend
  origin must be in backend `CORS_ALLOWED_ORIGINS`; credentialed CORS is enabled.
  Local `localhost:5173` → `localhost:8000` works with the default `SameSite=Lax`.
  Do not mix `localhost` and `127.0.0.1` between frontend and API.
- Truly cross-site HTTPS deployments require process settings
  `DJANGO_SESSION_COOKIE_SAMESITE=None` and `DJANGO_SESSION_COOKIE_SECURE=True`.
  Browser third-party-cookie restrictions still apply. No `.env` changes were made.
- Existing DRF authentication/CSRF behavior is preserved. If using an authenticated
  Django session, send its CSRF token in `X-CSRFToken`; anonymous chat does not
  require login. Responses have `Cache-Control: no-store`.

## Action schema

Only this structured envelope is executable; text in `message` is never an action:

```json
{"type": "ui_action", "action": "set_year", "parameters": {"year": 2042}}
```

| Action | Parameters |
| --- | --- |
| `select_area` | `area`: canonical string; `sa2_code`: nine-digit string |
| `set_year` | `year`: integer 2026–2052 |
| `set_active_factors` | `factors`: array; replaces the selection; `[]` clears it |
| `show_top_areas` | `year`: integer; `factor`: canonical name/null; `limit`: positive integer |
| `reset_view` | `{}` |

Factor identifiers: `population`, `housing`, `environment`, `green_space`,
`education`, `healthcare`, `transport`, `climate`; `schools` normalises to
`education`. Climate is legacy configuration, not a guarantee of available data.
The backend validates action names, parameter keys/types and JSON safety. It
does not execute frontend actions or claim that they succeeded. Send updated
`ui_state` after applying actions. No JavaScript, DOM selectors or code are
part of this contract. Unknown actions should be ignored and reported by the UI.
`show_top_areas` is a display request, not a calculated recommendation; project
positions are neutral axes, not higher-is-better scores. Overall score stays null
unless a separate approved personalised methodology supplies one.

## Errors and retries

| HTTP | Meaning |
| --- | --- |
| 400 | Invalid/empty message, unsupported fields or malformed JSON |
| 403 | Existing authenticated-session/CSRF policy rejected the request |
| 405 / 415 | Wrong method / non-JSON media type |
| 429 | Chat throttle (20 requests/minute under current settings) |
| 502 | Invalid model response or non-retried upstream failure |
| 503 | Assistant not configured, transient Gemini attempts exhausted, or session storage unavailable |
| 500 | Sanitised unexpected backend failure |

Example: `{"message":"The assistant service is temporarily unavailable. Please try again.","actions":[],"data":null,"error":{"code":"gemini_unavailable"}}`.
Raw SDK errors, SQL, stack traces and credentials are not returned.
Gemini requests allow **three total attempts**, retrying only 429/500/502/503/504
with 0.5s and 1s backoff. Other failures are not retried. SDK internal retries are
disabled and local tools/actions are not replayed when an upstream request retries.
Each Gemini attempt has the existing 30s timeout; the tool loop is capped at four
rounds. Coordinate frontend/proxy timeouts with this synchronous API (no streaming).
Do not automatically replay the entire POST or reapply actions after an uncertain
network outcome. No whole-chat idempotency key is implemented.

## Backend function review (2026-10-09)

A = complete for current backend contract; B = implemented, needs live RDS test;
C = partial; D = not implemented; E = depends on DS/business methodology.
"Complete" does not claim frontend execution or new live testing in this change.

| Function | Status | Evidence / remaining work |
| --- | --- | --- |
| `get_area_scores` | A | Verified view, user-confirmed EC2/RDS/Gemini flow |
| `compare_areas` | B | Resolution, selected factors, null handling and distinct-area checks tested offline; live cross-check prepared |
| `get_area_timeseries` | B | Chronological years, missing values, factor alias and projection metadata tested offline; live cross-check prepared |
| `search_areas` | B | Parameterised position thresholds implemented; validate base-table data on EC2 |
| `get_top_areas` | C | Named-factor position ordering implemented; live check pending; overall preference ranking needs DS formula |
| `get_change_rankings` | C | Increase/decrease implemented; live check pending; improvement/decline require methodology |
| `recommend_areas` | E | Eligibility prepared; matching/aggregation formula and target choices absent |
| `find_similar_areas` | E | Reference/candidate validation prepared; similarity metric/weights absent |
| `get_data_metadata` | B | Config queries implemented; live verification of remaining tables pending |
| `select_area` | A | Shared resolution; canonical identity; allowlisted action; frontend executes |
| `set_year` | A | Validated year action |
| `set_active_factors` | A | Validated factors and aliases; supports empty selection |
| `show_top_areas` | A | Validated display action only; ranking data remains separate |
| `reset_view` | A | Empty-parameter reset action |
| `get_ui_state` | A | Request-scoped frontend snapshot, pending actions and prior recommendations; no fabricated state |

Next backend priorities are live validation of **compare_areas**, then
**get_area_timeseries**. Their existing algorithms were preserved. No other
unfinished scoring functions were implemented in this change.

## Verification commands

From `backend`, with the project's virtual environment active:

```bash
python -m unittest ai_assistant.test_function_framework ai_assistant.test_chat ai_assistant.test_gemini_retry_sdk -v
```

These tests use synthetic rows, fake Gemini responses and cookie sessions; no
RDS or real Gemini requests. The installed-SDK test uses a fake HTTP transport/key
and skips if google-genai is unavailable.

On EC2, check project configuration and run the read-only data checks:

```bash
python manage.py check
python -m ai_assistant.test_get_area_scores_rds --run-on-ec2 --include-comparison-timeseries
```

The smoke test chooses real SA2 codes from 2042 view rows, compares two areas,
and cross-checks housing timeseries against the view. It creates no test database
and performs no migrations. If the Django session table is absent, apply the
existing sessions migration through the team's normal deployment process before
HTTP testing. The session feature itself writes conversation state to that table.

To test HTTP locally **on EC2**, use the running backend's URL, or start a
temporary loopback server in another terminal: `python manage.py runserver 127.0.0.1:8000`.
These requests call Gemini and RDS:

```bash
CHAT_URL=http://127.0.0.1:8000/api/ai/chat/
curl -i -c /tmp/m2050-chat.cookies -b /tmp/m2050-chat.cookies -H 'Content-Type: application/json' --data '{"message":"What do Clayton factor positions in 2042 tell us?"}' "$CHAT_URL"
curl -i -c /tmp/m2050-chat.cookies -b /tmp/m2050-chat.cookies -H 'Content-Type: application/json' --data '{"message":"Clayton - Central"}' "$CHAT_URL"
```

Use a canonical name/code actually returned by the first response for the second.
Preserve the cookie jar. Expected: both HTTP 200; first response asks for
clarification; second resumes the original 2042 question with real evidence.

**Send the frontend teammate:** this contract, the deployed API base URL, the
allowed frontend origin, and whether deployment is same-site or cross-site.
They should retain cookies, send one turn at a time, display `message`, use
`data` for evidence/candidates, and execute only the five allowlisted `actions`.
