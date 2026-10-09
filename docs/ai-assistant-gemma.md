# Gemma 4 model selection and native tool smoke test

The existing `service.py` already defaults to `gemma-4-31b-it` through
`os.getenv("GEMINI_MODEL", "gemma-4-31b-it")`. It was preserved. The two older
standalone smoke scripts now use that same default and read the environment
override after the existing client loads configuration.

No changes were made to the client, production tool schemas,
dispatcher, database functions/repository, session clarification, endpoint or
response/action contracts. Calls still use `client.interactions.create(...)`.
The existing 90-second request timeout and three-attempt primary retry policy, including
APITimeoutError and 0.5/1-second backoff, remain unchanged.

## Tool selection and compact evidence

`model_context.py` selects declarations from the existing registry using local
English intent rules and the previous turn's tool selection. A normal area,
comparison or recommendation request sends its data tool plus metadata and UI
context helpers (three declarations instead of fifteen). Compound requests can
include more tools. Greetings send none. Unrecognised requests default to area
data and context helpers; the model asks for clarification when needed.

The session remembers the small tool selection for follow-ups such as "What
about 2052?" and canonical SA2 selection. Native Interactions calls, retry/fallback,
dispatch, area clarification and frontend actions retain their existing flow.

Only the model-facing function result is compacted. It keeps canonical identity,
values, units, null/zero distinctions, quality flags, missing-data status,
ranking/interpretation warnings, errors and all ambiguity candidates. Long
rationale/methodology and redundant profile fields are omitted by default.
Explicit method, formula or source questions retain detailed evidence, including
across an area-clarification follow-up. Broad metadata reads omit unrelated
sections; targeted metadata requests keep the requested section's compact facts.
Public `data` and `actions` still contain their full validated evidence.

Offline synthetic comparison, recommendation and similarity payloads were about
45-54% smaller (JSON bytes, not measured token usage). No live model or RDS
validation of this optimisation was run. Smoke reports now include `tools_sent`
and `tool_result_bytes` alongside `models_attempted` for EC2 verification.

## Availability fallback

`GEMINI_MODEL` defaults to `gemma-4-31b-it`; `GEMINI_FALLBACK_MODEL` defaults to
`gemma-4-26b-a4b-it`. After the third primary attempt fails with HTTP 503, the
service makes **one** secondary-model attempt, for at most four API requests per
interaction. A blank fallback value disables fallback; an identical model is
also skipped. Each new interaction starts with the primary again.

Only the failed model request is resubmitted: input, tools, prompt, previous
interaction ID and generation settings are preserved. Completed local tools
are not executed again. HTTP 429/500/502/504 and APITimeoutError retain their
existing retries without fallback. Permanent errors and backend failures do not
trigger fallback. A failed fallback returns the existing safe ChatError.

Fallback is covered by offline tests, including the installed SDK's HTTP transport.
Live primary-to-secondary continuation still needs verification on EC2. Smoke
reports include `models_attempted` so a real model switch can be checked.

Google lists both model IDs in the
[Interactions overview](https://ai.google.dev/gemini-api/docs/interactions-overview)
and [API reference](https://ai.google.dev/api/interactions-api). Google also
documents [Gemma 4 function calling](https://ai.google.dev/gemma/docs/core/gemma_on_gemini_api).
These documents establish documented support; the smoke test verifies the actual
account/model/service combination with this project's selected tool declarations.

## Observed live results (2026-10-09)

The preferred `gemma-4-31b-it` model returned native function calls with all 15
existing declarations supplied. Real model requests executed existing backend
handlers using explicitly synthetic SQL fixtures, not RDS data.

| Scenario | Native call and final response |
| --- | --- |
| Single area | Passed; get_area_scores result returned to model; explanation matched positions |
| Comparison | Passed with paced requests; comparison explanation matched both profiles |
| Recommendation | Passed; priorities 5/3/2 and scores/ranks matched backend output |
| Ambiguity and canonical follow-up | Offline pass; live inconclusive: three HTTP 503 high-demand errors before any function call |

The initial unpaced comparison hit an HTTP 429 reporting a free-tier limit of
16,000 input tokens/minute. This was a quota failure, not a tool-support failure.
The comparison succeeded using test-only request spacing. During that initial
validation, no production retry policy or architecture was changed.
`gemma-4-26b-a4b-it` was not live-tested.
The ambiguity run exhausted the existing three-attempt policy with Google's
message that `gemma-4-31b-it` was experiencing high demand. It did not demonstrate
a function-calling incompatibility. No additional retry loop was introduced.

## Offline validation

From the repository root on this laptop:

```powershell
cd backend
py -3.13 -m unittest ai_assistant.test_model_context ai_assistant.test_chat ai_assistant.test_gemma_function_calling ai_assistant.test_function_framework ai_assistant.test_scoring_parity -v
py -3.14 -m unittest ai_assistant.test_gemini_retry_sdk -v
```

Result: 123 offline tests and one installed-SDK retry test passed. Model responses
are mocked in these tests, so this result alone does not prove native Gemma calls.
The focused tests execute the existing dispatcher and functions against the
existing synthetic SQLite fixture and verify area, comparison, recommendation,
ambiguity, canonical follow-up, and rejection of text without native tool steps.

## Live model test on the laptop

Use the interpreter that has google-genai installed. This uses the existing API
key normally, without printing it or changing `.env`. It calls Google, but never
RDS. Fixture values are test-only, not Melbourne project results.

```powershell
py -3.14 -m ai_assistant.test_gemma_function_calling --live --data-source fixture --model gemma-4-31b-it --request-spacing 65
```

The optional `--request-spacing 65` spaces API attempts in this test harness only;
it does not change the production service timeout or retry/backoff policy. It
helps avoid the observed free-tier input-token-per-minute quota. Allow several
minutes for all four scenarios.

Use `--scenario area`, `--scenario compare`, `--scenario recommend`, or
`--scenario ambiguity` to run one case. All four run by default; ambiguity also
tests a second turn in the same service state, using an explicit test-user choice
of a returned SA2 code. Each turn uses filtered existing declarations and the
grounding prompt, which now explains compact evidence and targeted metadata reads.

The test checks native `function_call` steps, matching `function_result` delivery,
real local handler execution and final text/evidence. It never turns model text
into executable JSON. Read the final prose alongside its evidence to verify
grounding; a nonempty explanation alone is not a semantic grounding guarantee.
The test stops on a failed scenario and reports SDK status/type/message with the
configured key redacted. A connection failure, timeout or quota failure does not
establish that native tools are unsupported. No JSON router is implemented.

## EC2 deployment

Copy these changed/new files into the matching directories of the existing
deployment:

```text
backend/ai_assistant/service.py
backend/ai_assistant/model_context.py
backend/ai_assistant/prompt.py
backend/ai_assistant/test_model_context.py
backend/ai_assistant/test_chat.py
backend/ai_assistant/test_gemini_retry_sdk.py
backend/ai_assistant/test_gemma_function_calling.py
docs/ai-assistant-gemma.md
docs/ai-chat-api.md
```

Deploy `service.py`, `model_context.py` and `prompt.py` together.
Do not copy `.env`, API keys or SSH keys. There are no requirements changes,
migrations, or frontend deployment changes for this work.

In the deployed backend directory, with its existing virtual environment active:

```bash
export GEMINI_MODEL=gemma-4-31b-it
export GEMINI_FALLBACK_MODEL=gemma-4-26b-a4b-it
python manage.py check
python -m unittest ai_assistant.test_model_context ai_assistant.test_chat ai_assistant.test_gemma_function_calling ai_assistant.test_gemini_retry_sdk -v
python -m ai_assistant.test_gemma_function_calling --live --data-source rds --model gemma-4-31b-it --request-spacing 65
```

To smoke-test the comparison that previously exhausted HTTP 503 retries:

```bash
GEMINI_MODEL=gemma-4-31b-it GEMINI_FALLBACK_MODEL=gemma-4-26b-a4b-it python -m ai_assistant.test_gemma_function_calling --live --data-source rds --scenario compare --request-spacing 65
```

Check `models_attempted` in the report. Fallback appears only if a model interaction
exhausts its primary retries with HTTP 503; healthy primary requests do not force it.

Recheck the outstanding live ambiguity case:

```bash
python -m ai_assistant.test_gemma_function_calling --live --data-source rds --model gemma-4-31b-it --scenario ambiguity --request-spacing 65
```

This is the exact live EC2 smoke test. It initialises the existing Django settings,
uses the existing Django connection and real handlers, and exercises all four
scenarios. It expects 2042 and the two known canonical Clayton areas to exist;
otherwise it reports a data failure instead of inventing a replacement. Its
service-state follow-up does not itself test browser cookie transport.

For the smaller alternative, run the same test with `--model gemma-4-26b-a4b-it`.
With that primary and the default fallback, the identical secondary is skipped.

Set `GEMINI_MODEL=gemma-4-31b-it` and `GEMINI_FALLBACK_MODEL=gemma-4-26b-a4b-it`
in the **existing backend process environment**
and restart that process using its existing deployment procedure. Exporting the
variable in a terminal only affects commands started from that terminal. The
repository does not identify the EC2 process manager, service name or deployment
path, so no production restart command is guessed here. If the existing service
uses systemd, its unit/override should supply:

```ini
[Service]
Environment="GEMINI_MODEL=gemma-4-31b-it"
Environment="GEMINI_FALLBACK_MODEL=gemma-4-26b-a4b-it"
```

Check any existing EnvironmentFile or process-manager configuration for a model
override: an explicitly configured model overrides the Python default, and a
systemd EnvironmentFile can take precedence over an Environment directive. Leave
credentials and `.env` unchanged. Verify the deployed model in the smoke output
and in the actual process configuration before switching production traffic.

## HTTP smoke with session cookies

Against the existing deployed endpoint (replace the base URL if it does not
listen on this loopback address):

```bash
CHAT_URL=http://127.0.0.1:8000/api/ai/chat/
curl -sS -c /tmp/m2050-gemma.cookies -b /tmp/m2050-gemma.cookies -H 'Content-Type: application/json' --data '{"message":"What do Clayton factor positions in 2042 tell us?","reset_context":true}' "$CHAT_URL"
curl -sS -c /tmp/m2050-gemma.cookies -b /tmp/m2050-gemma.cookies -H 'Content-Type: application/json' --data '{"message":"Clayton - Central"}' "$CHAT_URL"
```

The first turn should return the structured ambiguity and candidates; the second
uses a returned canonical name and resumes the 2042 request. Both retain the
existing `{message, actions, data}` envelope. Start a fresh test conversation when
switching models; no automatic session reset or session-logic change was added.
