# Broker outcome release

[Approved POC decision](../../PRD.md#broker-outcome-release) · Project owner direction

## User need

The underwriter needs to review exactly what the broker will see. The broker needs timely [case progress](../broker-status/README.md) without premature disclosure.

## Agreed behavior

Only an [authorized underwriter](../access/README.md) can release a final human quote or decline. Recording the decision in the [decision panel](../decision-panel/README.md) updates the generic status to **Decision made**. Keep the outcome and unsent message out of broker screens, response data and alerts.

The underwriter reviews the broker-facing message against the final decision and clicks **Send**. Release only that reviewed message and outcome to the broker who owns the case. Keep internal notes, model advice, scores, evidence, assistant findings and override rationale private.

A referral remains **Under review** during escalation. A recommendation, referral, decision save or policy handoff cannot release an outcome. The same release rule applies to a later authorized quote or decline after escalation.

Verify the [required decision data](../../PRD.md#required-decision-data), including applicable quote terms or the decline reason and the evidence-based rationale, before recording a decision. These internal fields do not automatically populate the broker message.

The same explicit Send starts one [policy handoff](../policy-handoff/README.md) for the final outcome. Release the reviewed message without waiting for the policy API. A retry only targets the policy system. Internal rationale never becomes broker-facing through this integration.

## Acceptance examples

| Scenario | Expected broker experience |
| --- | --- |
| Final quote saved, message reviewed, panel closed without Send | Decision made. Neither the quote nor unsent text is visible, including after refresh. |
| Underwriter reviews a decline and clicks Send | Decision made. The owning broker sees the reviewed decline. A second broker cannot access it. |
| Guide exception requires referral despite model advice to quote | Under review throughout escalation. No final outcome is available to send. |
| Senior underwriter later records a permitted quote | Decision made without quote details until that underwriter reviews the message and clicks Send. |

## Verification plan and open questions

Repeat the before-and-after checks for both outcomes using synthetic cases and no external delivery. Check broker-visible responses and direct case links. Verify an assistant or admin without underwriting authority cannot release a message. Compare the [proposed audit events](../audit/README.md) with the decision and release steps in the [workflow](../../workflow.excalidraw).

The [broker bell](../broker-notifications/README.md) shows a release alert. External notification channels remain open. How should the message be composed? Automatic draft generation is outside the confirmed requirements.

## Version 0 status

The Chrome test recorded a senior quote and explicitly released it. The server test confirmed the broker could not read quote terms before release. See the [backend verification report](../version-zero/README.md).

The default quote message places coverage, premium, limits and deductible on separate lines and places conditions in their own section. The preview is read-only. Revise the decision to change terms before Send. The server generates both the preview and the broker message from the recorded decision. The database test verified that submitted message text cannot override the recorded amount. Chrome verified that the preview and broker view match.
