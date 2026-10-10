# Flash-Lite migration and native tool smoke test

The default primary is now `gemini-3.5-flash-lite`, using the existing
`GEMINI_MODEL` environment override. The default `GEMINI_FALLBACK_MODEL` is
`gemma-4-31b-it`. The older standalone scripts use the same primary default.
The historical documentation and smoke module filenames are retained.

No changes were made to the client, production tool schemas,
dispatcher, database functions/repository, session clarification, endpoint or
response/action contracts. Calls still use `client.interactions.create(...)`.
The existing 90-second request timeout and three-attempt primary retry policy, including
APITimeoutError and 0.5/1-second backoff, remain unchanged.

No explicit thinking configuration is sent. Google's
[thinking documentation](https://ai.google.dev/gemini-api/docs/thinking) lists
`minimal` as Flash-Lite's default, so no extra setting is needed. The installed
google-genai 2.28.0 Interactions schema supports `thinking_level` and `minimal`;
leaving it unset also preserves compatibility with the Gemma fallback.

## Live EC2/RDS validation (2026-10-10, Australia/Sydney)

The current primary passed native function calling against real RDS data using
the existing EC2 Django configuration. Tests ran in an isolated temporary copy
of the assistant package, overlaying the changed service/smoke code and then
the prompt correction. Production files, service configuration and `.env` were
not replaced; the production service was not restarted.

| Scenario | Result | API attempts | Input tokens | Output tokens | Tool-result bytes | Elapsed |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| area | PASS | 2 | 8,440 | 222 | 483 | 14.4s |
| compare (corrected prompt rerun) | PASS | 2 | 8,684 | 403 | 3,149 | 15.2s |
| recommend | PASS | 2 | 8,904 | 333 | 4,591 | 21.4s |
| ambiguity and canonical follow-up | PASS | 4 | 16,896 | 343 | 301 + 483 | 38.7s |

Every request used Flash-Lite, with zero HTTP 429 and zero HTTP 503 responses;
no fallback was needed. All four scenarios sent only the scenario's data tool,
`get_data_metadata` and `get_ui_state`. Token counts above are sums of the actual
`response.usage.total_input_tokens` and `total_output_tokens`, not estimates;
reported thought tokens were zero. Timings include test-only five-second request
spacing. This is a smoke sample, not a load test or a latency benchmark.

The original comparison passed structural checks but its prose labelled a
population position with density units. A three-line prompt clarification now
states that positions are dimensionless and units apply only to raw values.
The comparison rerun removed that error. The original comparison took 19.8s,
used 8,580 input / 641 output tokens and two API attempts. Including that run,
there were twelve live API attempts, all successful. Only comparison was rerun
after the prompt correction; other rows are from the initial complete run.

Recommendations correctly reported East Melbourne (95), South Yarra - West (90)
and Parkville (88), matching the backend ranking and requested 5/3/2 priorities.
The model fetched the default five candidates and explained the requested top
three. Ambiguity returned both Clayton candidates, then resumed the original
2042 request using Clayton - Central's SA2 code `212051568`.

Flash-Lite is the recommended primary for this project based on this successful
run and the user's reported quota (15 RPM / 250K TPM / 500 RPD), compared with
Gemma's reported 16K TPM and repeated 429/503 failures. Both support the existing
native flow. This run does not establish that future rate or demand failures
cannot occur, nor that Flash-Lite is faster than Gemma under identical load.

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
45-54% smaller (JSON bytes, not measured token usage). The Flash-Lite EC2 run above
also verified filtered declarations and compact result delivery. Smoke reports
include `tools_sent` and `tool_result_bytes` alongside `models_attempted`.

## Availability fallback

`GEMINI_MODEL` defaults to `gemini-3.5-flash-lite`; `GEMINI_FALLBACK_MODEL` defaults to
`gemma-4-31b-it`. After the third primary attempt fails with HTTP 503, the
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
and [API reference](https://ai.google.dev/api/interactions-api). The
[Flash-Lite model page](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite)
also lists native function calling support.
These documents establish documented support; the smoke test verifies the actual
account/model/service combination with this project's selected tool declarations.

## Historical Gemma fixture results (2026-10-09)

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
py -3.14 -m unittest ai_assistant.test_model_context ai_assistant.test_chat ai_assistant.test_gemma_function_calling ai_assistant.test_function_framework ai_assistant.test_scoring_parity ai_assistant.test_gemini_retry_sdk -v
```

Result: 127 offline tests passed, including the installed-SDK retry check. Model
responses are mocked in these tests; live validation is reported separately above.
The focused tests execute the existing dispatcher and functions against the
existing synthetic SQLite fixture and verify area, comparison, recommendation,
ambiguity, canonical follow-up, and rejection of text without native tool steps.

## Live model test on the laptop

Use the interpreter that has google-genai installed. This uses the existing API
key normally, without printing it or changing `.env`. It calls Google, but never
RDS. Fixture values are test-only, not Melbourne project results.

```powershell
py -3.14 -m ai_assistant.test_gemma_function_calling --live --data-source fixture --model gemini-3.5-flash-lite --scenario all --request-spacing 5
```

`--request-spacing 5` spaces attempts in this test harness only, below the reported
15 RPM limit for this isolated run. It does not pace production traffic or change
retry/backoff. Other clients sharing the same quota can still cause rate limits.
When testing Gemma, use `--request-spacing 65` for its much smaller TPM quota.

Use `--scenario area`, `--scenario compare`, `--scenario recommend`, or
`--scenario ambiguity` to run one case. All four run by default; ambiguity also
tests a second turn in the same service state, using an explicit test-user choice
of a returned SA2 code. Each turn uses filtered existing declarations and the
grounding prompt, which now explains compact evidence and targeted metadata reads.

The test checks native `function_call` steps, matching `function_result` delivery,
real local handler execution and final text/evidence. It never turns model text
into executable JSON. Read the final prose alongside its evidence to verify
grounding; a nonempty explanation alone is not a semantic grounding guarantee.
The test reports each requested scenario, including failures, and returns a
nonzero exit status if any fails. Every report includes error counts, attempts,
successful model IDs, SDK usage (null when absent), reported token totals and
elapsed time. Failed-request token use is never estimated. `primary_model_only`
and `models_succeeded` prevent attributing a fallback's success to Flash-Lite.
SDK messages redact the configured API key. No JSON router is implemented.

## EC2 deployment

Changed files for this migration:

```text
backend/ai_assistant/service.py
backend/ai_assistant/prompt.py
backend/ai_assistant/test_chat.py
backend/ai_assistant/test_gemini.py
backend/ai_assistant/test_function_calling.py
backend/ai_assistant/test_gemma_function_calling.py
docs/ai-assistant-gemma.md
docs/ai-chat-api.md
```

The existing GitHub deployment workflow can deploy the backend on its configured
branches. For a manual deployment, run this from the local repository root:

```powershell
scp backend/ai_assistant/service.py backend/ai_assistant/prompt.py backend/ai_assistant/test_chat.py backend/ai_assistant/test_gemini.py backend/ai_assistant/test_function_calling.py backend/ai_assistant/test_gemma_function_calling.py ubuntu@15.134.187.20:/home/ubuntu/melbourne2050/backend/ai_assistant/
ssh ubuntu@15.134.187.20
```

No credentials, `.env`, dependency changes or database migrations are included.
On EC2, validate the uploaded code with the existing virtual environment:

```bash
cd /home/ubuntu/melbourne2050/backend
source .venv/bin/activate
export GEMINI_MODEL=gemini-3.5-flash-lite
export GEMINI_FALLBACK_MODEL=gemma-4-31b-it
python manage.py check
python -m unittest ai_assistant.test_model_context ai_assistant.test_chat ai_assistant.test_gemma_function_calling ai_assistant.test_gemini_retry_sdk -v
python -m ai_assistant.test_gemma_function_calling --live --data-source rds --model gemini-3.5-flash-lite --scenario all --request-spacing 5
```

For just the recommendation scenario:

```bash
python -m ai_assistant.test_gemma_function_calling --live --data-source rds --model gemini-3.5-flash-lite --scenario recommend --request-spacing 5
```

Check `models_attempted` in the report. Fallback appears only if a model interaction
exhausts its primary retries with HTTP 503; healthy primary requests do not force it.

This is the exact live EC2 smoke test. It initialises the existing Django settings,
uses the existing Django connection and real handlers, and exercises all four
scenarios. It expects 2042 and the two known canonical Clayton areas to exist;
otherwise it reports a data failure instead of inventing a replacement. Its
service-state follow-up does not itself test browser cookie transport.

For a Gemma baseline, use `--model gemma-4-31b-it --request-spacing 65`. Identical
primary/fallback model IDs skip fallback. Keep old and new runs separate.

After validation, set the production process environment. Shell exports above
affect only smoke commands, not the running systemd unit. Run:

```bash
sudo systemctl edit melbourne2050.service
```

Add the following override (this leaves the backend `.env` unchanged):

```ini
[Service]
Environment="GEMINI_MODEL=gemini-3.5-flash-lite"
Environment="GEMINI_FALLBACK_MODEL=gemma-4-31b-it"
```

Then restart the known service:

```bash
sudo systemctl daemon-reload
sudo systemctl restart melbourne2050.service
sudo systemctl is-active melbourne2050.service
```

An existing explicit environment override still wins over Python defaults.
If an EnvironmentFile is added later, ensure it does not override these model
IDs. No systemd edit or production restart was performed during this validation.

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
