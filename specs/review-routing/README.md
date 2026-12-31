# AI review routing

[Project owner decision](../../PRD.md#review-routing) · Two signals agreed. Direct underwriting requires evidence confidence strictly above 0.98 for valid AI assessments, subject to the checks below. Gemma via OpenRouter is selected for the demo. See the [provider and prompt spec](../ai-provider/README.md). The local OpenRouter text assessment has passed a live synthetic submission.

## User need

An underwriter needs to distinguish unreliable evidence from reliable evidence of a poor fit.

## Agreed signals

- **Evidence confidence (0–1)** describes confidence that material information is complete and reliable enough to assess the risk.
- **Guideline fit (0–1)** measures alignment with the underwriting guide. Higher means more favorable. A low fit can be supported by excellent evidence.

Keep both signals internal and separate. Never average them, interpret either as a calibrated probability or treat missing evidence as poor fit.

## Agreed case panel visibility

Show separate, clearly labeled values for both signals in the same case panel to underwriting assistants, the assigned underwriter and authorized higher-level reviewers throughout escalation. Show “Unavailable” when fit cannot be assessed. Preserve a valid 0 as numeric zero. Visibility does not require assistant review on a direct path.

## Required visibility checks

- Inspect the same case as an underwriting assistant and assigned underwriter, then escalate to an authorized senior reviewer and Chief Underwriting Officer. At every step both signals remain visible together with unchanged meanings.
- Repeat with unavailable fit and with valid fit 0. Only the latter shows a low numeric value. No missing result renders as zero or as a negative label.
- Check broker pages, returned data and alerts for both signals. Neither values nor labels may be exposed. Verify unauthorized reviewers cannot access the case.

## Required review before any bypass

Any [post-submission flag](../assistant-flags/README.md) requires assistant review, even at either extreme of guideline fit. This includes claims-history warnings that allowed submission. The assistant can verify evidence internally or request clarification. Flagged cases still proceed to human underwriting.

## Routing for unflagged cases

After [assignment](../assignment/README.md), show all warnings immediately to the assigned underwriter. Keep review flags separate from both model signals.

1. Assess evidence first. If confidence is 0.98 or lower, or material evidence is insufficient, send the case to the assistant for review and [clarification](../notifications/README.md), then human underwriting. Mark fit unavailable when the risk cannot be assessed. An apparent extreme fit cannot bypass this check.
2. With sufficient evidence, use the previous directional bands for fit only. The middle band adds assistant review. Both outer bands go directly to human underwriting.
## Manual flow when AI is unavailable

The owner confirmed that disabled AI, timeouts, rate limits and rejected model responses continue through manual review. Show the output as unavailable and apply the existing local checks. A local flag such as missing claims history still routes to the underwriting assistant. Otherwise the assigned underwriter reviews directly. Provider failure alone adds no assistant step. A valid response with evidence flags still follows the flagged-case rules.

Every path preserves warnings, ownership, [mandatory referrals and authority limits](../triage/README.md). Only an authorized [Underwriter](../access/README.md) decides to quote, decline or refer. Preserve initial values for [feedback](../scoring-feedback/README.md).

## Acceptance examples

Assume no flags in this table. “Sufficient” means evidence confidence strictly above 0.98. Repeat the outer bands with any confirmed flag and expect assistant review before the underwriter.

| Evidence | Fit | Expected path |
| --- | --- | --- |
| Material facts missing, assessment impossible | Unavailable | Assistant then human underwriter. No negative label. |
| Material evidence unreliable | Apparent 0.95 | Assistant then human underwriter despite apparent fit |
| Sufficient | 0 or 0.2999 | Negative, direct to human underwriter |
| Sufficient | 0.3, 0.5 or 0.8 | Assistant then human underwriter |
| Sufficient | 0.8001 or 1 | Positive, direct to human underwriter |
| Invalid confidence | Any | Manual flow using local checks |
| Sufficient | Unexpectedly missing or 1.01 | Manual flow using local checks |

## Verification plan

Check unrounded confidence at 0.9799, 0.98 and 0.9801 with no flags and fit 0.95. The first two route to assistant review. An unresolved flag still requires assistant review above the cutoff. Compare unrounded fit at both boundaries. With sufficient evidence, a fit of 0.1 and confidence of 1 must stay negative. A fit of 0.95 with a guide exception still requires human referral. A $12M risk still exceeds standard quote authority. Verify warnings remain visible on all paths.

## System impact and open questions

See the [workflow](../../workflow.excalidraw). Which evidence is material for each coverage? Who handles direct-case clarification?

## Version 0 status

The local build uses a strict confidence threshold above 0.98 and tests the inclusive fit boundaries. Without an AI result the workbench abstains from a fit-based disposition and keeps authority checks active. See the [backend verification report](../version-zero/README.md).

## Reviewer correction · 31 December 2026

**Status** — Implemented locally at the project owner’s request. Hosted verification pending.

Scoring uses the assessment date, active report dates and years, and the same five-year and 0–90 day check as local routing. Treat the broker’s confirmed amount as resolving the original choice. Keep new discrepancies reviewable. No warning or authority gate is bypassed.

See [local verification](#local-verification). Deployment is unverified.

### Composite checks requested by the owner · 31 December 2026

Exercise three isolated portal flows with real workbooks and PostgreSQL. Confirm a conflicting building value, request and upload missing history, then verify it. Refer a current $12M submission to Senior. Require CUO for $51M with a live assessment. Each path must protect the unreleased decision, deliver the final outcome to the broker and preserve the Auditor timeline. Run `tests/live_review.py` explicitly with a dedicated local database. Require real OpenRouter assessments on each submission and the broker reply. Local fallback fails the check. Inspect model reasons for false freshness or repeat conflict warnings. These paid checks are excluded from the offline suite.

Use `./run-local.sh test` to prepare dependencies and verify offline behavior. For the separate live checks, configure a test-only OpenRouter key in the ignored local environment and run `./run-live-review.sh`. This sends synthetic data to OpenRouter and consumes provider credits. The live test database keeps its own allowance counters. No credentials or provider responses belong in Git.

## Local verification

On 31 December 2026, three live OpenRouter workflows on isolated PostgreSQL completed release and audit. The first run exposed a repeated value conflict. The revised run accepted the $3M confirmation, moved confidence from 0.4 to 1.0 after the report, and recognized the current $12M case report. It routed $12M to Senior and $51M to CUO. The second run used 17 calls. Results can vary. A separate draft wording correction was checked against saved live snapshots and offline tests after that run. No further provider run or hosted deployment was performed.

The [system design](../../system.excalidraw) and [preview](../../system.png) show the assessment inputs, local fallback and staff draft context. The broker workflow itself did not change.
