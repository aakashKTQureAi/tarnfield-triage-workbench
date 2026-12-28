# Scoring feedback

[Project owner goal](../../PRD.md#scoring-feedback) · Improve the initial score over time. The scoring target remains open.

## User need

Reviewers need to distinguish a problem with the evidence from disagreement about what to do with a risk.

## Scope and behavior

Keep the initial [routing score](../review-routing/README.md) and evidence available alongside two distinct kinds of feedback in the [case record](../audit/README.md).

- **Assistant correction** records a factual change, its source and the original and corrected values when an assistant reviewed the case. A bypassed case has no assistant assessment.
- **Underwriter judgment** records the human decision and rationale, including any guide exception or authority constraint. Referral can follow a mandatory rule even when the evidence is accurate.

Do not infer a target label from a correction, the absence of a correction or an underwriting outcome. Feedback does not retrain a model, change thresholds or reroute cases automatically.

## Proposed evaluation loop

1. Define what the score should measure and how reviewers will assess it.
2. Sample cases from both direct bands alongside uncertain cases. This retrospective sample would help detect errors that assistant corrections alone cannot reveal. It would add no routine assistant step.
3. Test candidate thresholds offline against the current 0.3 and 0.8 boundaries on the same reviewed examples. Compare missed issues and assistant workload by band.
4. Seek human approval before adopting any change. No candidate threshold is approved by this proposal.

## Acceptance examples and verification plan

- A 0.5 case has a corrected building value and a mandatory referral. Verify the original score, source correction and human rationale remain distinguishable.
- A 0.9 case goes directly to underwriting. Verify its decision is available without fabricating assistant feedback or treating the outcome as a score label.
- Repeat the boundary examples after recording feedback. Confirm routing stays unchanged. No implementation has been tested.

## Open questions

What does a positive score predict? What evidence establishes an error? Who would review candidate changes?
