# AI review routing

[Project owner decision](../../PRD.md#review-routing) · Approved POC bands. OpenAI is the planned provider. No model has been selected.

## User need

Focus assistant effort on uncertain submissions while keeping the underwriter responsible for every decision.

## Scope and behavior

After [assignment](../assignment/README.md), agents prepare the case and produce a directional score from 0 to 1. The target of positive and negative remains undefined. Do not interpret the score as a calibrated probability, a recommendation to quote or decline, or a measure of decision authority.

The assigned underwriter sees every outstanding warning immediately on submission. Keep warnings available for assistant preparation. Route only the inclusive middle band to an assistant. The assistant reviews the evidence, requests [clarification](../notifications/README.md) if needed and passes the case to the underwriter. Outer bands bypass that step. The score stays internal and never changes ownership.

Keep the original result available for [scoring feedback](../scoring-feedback/README.md). Later reviews do not update the live model or thresholds.

## Acceptance examples

| Score | Direction | Next reviewer and handoff |
| --- | --- | --- |
| 0 or 0.2999 | Negative | Human underwriter directly |
| 0.3 | Uncertain | Assistant then human underwriter |
| 0.35 or 0.5 | Uncertain | Assistant then human underwriter |
| 0.8 | Uncertain | Assistant then human underwriter |
| 0.8001 or 1 | Positive | Human underwriter directly |

**Proposed fallback.** For a missing, nonnumeric, nonfinite or out-of-range score, request manual review without assigning a direction or substituting a default. Examples include an empty response, −0.01 and 1.01. The fallback reviewer remains open.

## Verification plan

Use the cases above to check both boundaries without rounding across a threshold. Repeat with a stale claims warning. Verify immediate underwriter visibility and no additional assistant step for either outer band. For a positive guide exception, require a human referral. For a negative $12M risk, verify no automatic decline and no standard underwriter quote authority. Every path retains the [guide and authority rules](../triage/README.md) and [decision record](../audit/README.md). No implementation has been tested.

## System impact and open questions

See the [workflow](../../workflow.excalidraw). What should the score measure? Which model should produce it? Who handles missing or invalid results? How should an underwriter request clarification on a direct case?
