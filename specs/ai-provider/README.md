# AI provider, cost and prompts

**Status** — Gemma 4 26B A4B on OpenRouter selected for the hosted demo. Standalone text tests passed. The owner’s case-assessment adapter passed a live synthetic submission in an isolated database. Release verification and portal integration for scanned documents remain open.

**Source** — Project owner discussion and live synthetic tests.

**PRD** — [AI model and spending decisions](../../PRD.md#ai-model-and-spending-decisions)

## User need

Show evidence-backed triage in the hosted demo with a low inference bill and predictable structured results.

## Decision and rationale

Use `google/gemma-4-26b-a4b-it` through OpenRouter pay-as-you-go. Gemma passed both structured text smoke tests, accepts image input for the planned scan test, and had lower listed rates than the OpenAI models considered. OpenRouter allows us to require JSON Schema support when selecting a provider and compare GLM 5.3 Flash through the same API. Keep GLM as a comparison candidate until it shows an improvement worth the added requests. [Gemma](https://openrouter.ai/google/gemma-4-26b-a4b-it), [GLM](https://openrouter.ai/z-ai/glm-5.3-flash), [routing controls](https://openrouter.ai/docs/guides/routing/provider-selection).

Hosted Ollama was considered. Its listed Gemma and GLM rates were higher in the comparison, the forecast did not justify a subscription, and Ollama Cloud did not support strict structured outputs at the time. The pinned free Gemma route hit a shared-provider rate limit, so the smoke tests used the paid Gemma route. [Ollama pricing](https://ollama.com/pricing), [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs).

| Route | Estimated usage for 100 submissions |
| --- | ---: |
| Gemma 4 on OpenRouter | $0.06 |
| GLM 5.3 Flash on OpenRouter | $0.08 |
| GPT-6 Luna on OpenAI | $0.20 |
| GPT-5.4 mini on OpenAI, the Version 0 default | $1.65 |
| Gemma 4 on Ollama Cloud | $0.22 |
| GLM 5.3 Flash on Ollama Cloud | $0.25 |

The estimate assumes 10,000 billed input tokens and 2,000 billed output tokens per submission across all calls. It excludes fees and extra retries. Actual cost depends on provider rates, scan sizes and request volume. [GPT-6 Luna pricing](https://developers.openai.com/api/docs/models/gpt-6-luna), [GPT-5.4 mini pricing](https://developers.openai.com/api/docs/models/gpt-5.4-mini).

## Cost priorities and behavior

1. Parse spreadsheets and searchable PDFs locally first. Use vision for scans that need it. Bound document sizes, input and output, and preserve manual review on provider failures.
2. Start with one model. Compare GLM on the same cases and measure cost per usable result, evidence accuracy, schema validity and latency before adding another call to the workflow.
3. Track provider-reported usage and price. The proposed $5 allowance is a planning figure. Version 0 currently counts calls. A hard dollar ceiling requires separate enforcement.
4. Keep credentials server-side and use strict schemas with local Pydantic validation. Python enforces authority limits and mandatory referrals. The underwriter makes and releases the final decision.

## Embedding model for retrieval evaluation

Use OpenRouter's `openai/text-embedding-3-small` as the first semantic retrieval baseline. It embeds approved de-identified descriptions and offline held-out queries at a separate daily call cap. Gemma continues to handle advisory reasoning. [Model and pricing](https://openrouter.ai/openai/text-embedding-3-small) · [Lifecycle and evaluation](../hybrid-case-search/README.md).

## Prompt register

### Extraction smoke test

Use the following as the user message. The strict schema requires an integer `building_value_usd` and a boolean `claims_report_present`.

```text
The building is insured for $3,000,000. No claims report was provided. Extract the building value as an integer in USD and indicate whether a claims report was provided.
```

Expected and observed output was `{"building_value_usd":3000000,"claims_report_present":false}`. The actual document extraction instructions live in [vision.py](../../server/vision.py#L6).

### Corrected case assessment prompt

Use this as the system message for the standalone test. The project owner added it as the instruction passed to `generate()` in [score()](../../server/analysis.py#L27). Pass case facts in the user message. The app wrapper identifies that input as untrusted data.

```text
Assess the submission using only the supplied evidence and the Tarnfield demo rules.

Missing, incomplete, or stale claims history is a warning. The broker may
still submit. Flag the issue for underwriting assistant review and ask for
five years of claims history in a report issued within the last 90 days.
When this gap prevents a reliable assessment, return null for fit. Missing
evidence does not imply poor guideline fit or justify a decline.

Flag unreadable documents, uncertain extraction, unresolved discrepancies,
unexplained risk details such as a prior fire, and unclear guideline
applicability. Honor the broker-confirmed building value and flag conflicts
that remain. A documented guide exception requires referral.

Confidence measures evidence completeness and reliability. Fit measures
guideline alignment separately. Cite the file and page or row when available.
For missing evidence, state what is missing and suggest the next check.
Do not invent facts, prices, or exclusions, or make a coverage decision.
```

### Triage smoke test input

```text
Building schedule, row 8: insured building value is USD 3,000,000. Intake inventory: no claims report was provided. The demo guide asks for five years of claims history in a report issued within the past 90 days.
```

The strict schema requires `confidence` from 0 to 1, `fit` from 0 to 1 or null, and string arrays for `flags` and `reasons`. Expect null fit, a missing claims history flag linked to the intake inventory, and a reason that allows submission and calls for assistant review. The confidence score can vary.

## Verification and acceptance

| Check | Result |
| --- | --- |
| Paid Gemma structured extraction | Exact expected result, 154 tokens, $0.000009262 |
| Paid Gemma triage with the initial prompt | Valid schema, null fit and missing claims history flag, 198 tokens, $0.00002244 |
| Corrected prompt | The owner added it to `score()`. Live retest pending. The initial test called the claims report mandatory and prompted the correction. |
| Backend case assessment and explanation | Two successful live calls, $0.000035268549 total. Staff visibility, broker privacy and simulated 429 fallback passed. |
| Synthetic PNG through OpenRouter | Standalone Reading schema passed. Gemma extracted $3,250,000, reported no claims history and marked the scan readable. Cost was $0.00003346983. The source was the document title rather than an explicit page reference. |
| Live scan upload and GLM comparison | Pending. Mocked PNG and JPEG, disabled AI, oversized file, PDF skip and failure handling passed. |

For the next increment, verify text first through the broker-to-staff workflow, then test a scan. Confirm flags and model reasons stay internal, a provider failure allows manual review, and the model cannot override referral or authority rules.

## System impact and open decisions

The [editable architecture](../../system.excalidraw) shows Gemma via OpenRouter as the selected demo path. [infer()](../../server/ai.py#L29) still uses the OpenAI Responses API. The owner added an OpenRouter adapter for case assessment and explanation. The staff label identifies OpenRouter or OpenAI when scoring succeeds. The owner confirmed the manual fallback. Local evidence flags continue to route to assistants. Otherwise the assigned underwriter reviews directly. Verify scan formats, output conformance, provider routing and a dollar ceiling before the hosted review.

The legacy mock selects OpenAI explicitly. With the local configuration still selecting OpenRouter, mypy and all 36 tests passed. The new OpenRouter mock verifies strict schema requests, a valid structured response, and fallback for rate limits, invalid responses and truncated output.

For the first scan increment, send one bounded PNG or JPEG as a Chat Completions image content part. Require the existing Reading schema and retain local facts on failure. Preserve original file identity and version. Live portal upload and page-specific citations remain to be verified. Show a [nonblocking replacement warning](../document-readability/README.md) for unreadable scans, including PDFs, during the draft upload check. Word support is deferred.

## Reviewer correction · 31 December 2026

**Status** — Implemented locally at the project owner’s request. Hosted verification pending.

The OpenRouter structured generation path logs a response schema name and a failure category for application allowance, provider HTTP status, timeout or other failure. Never include payloads, keys or exception text. Existing manual fallback and spending limits remain unchanged. Missing credentials and disabled AI still skip generation.

Offline suite passed. See [live workflow results](../review-routing/README.md#local-verification). Deployment is unverified.
