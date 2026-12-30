# Scoring feedback

[Project owner goal](../../PRD.md#scoring-feedback) · Improve evidence confidence and guideline fit separately over time.

## User need

Reviewers need to distinguish a problem with the evidence from disagreement about what to do with a risk.

## Scope and behavior

Keep the initial [evidence confidence and guideline fit](../review-routing/README.md), including unavailable fit and its reason, with the original evidence available alongside two distinct kinds of feedback in the [case record](../audit/README.md).

- **Assistant correction** records a factual change, its source and the original and corrected values when an assistant reviewed the case. A bypassed case has no assistant assessment.
- **Underwriter judgment** records the human decision and rationale, including any guide exception or authority constraint. Referral can follow a mandatory rule even when the evidence is accurate.

Do not infer a target label from a correction, the absence of a correction or an underwriting outcome. Feedback does not retrain a model, change thresholds or reroute cases automatically.

[Insurer data setup](../insurer-onboarding/README.md) is optional. Start with defaults and return later for evaluation alone or explicitly chosen training and evaluation. Fitting model parameters is separate from adjusting thresholds. No candidate activates automatically. Use corrections as evidence for a reviewed readiness label. Preserve what was known at intake separately from later corrections, decisions and reasons.

AI extracts what the underwriter verified and why they justified an override from the free-text comment for later evaluation. Store this derived summary separately, linked to the verbatim audit comment. Preserve omissions rather than inventing reasons. [Automatic curation](../review-dataset/README.md) supplies review candidates only. No direct learning occurs.

Use [submitted staff draft changes](../staff-form-drafts/README.md) as evaluation candidates. Preserve whether a change corrects evidence, reflects underwriting judgment or edits wording. The categorization method remains open. Keep the original evidence available at drafting time and separate the held-out cases from cases used for training.

## Proposed evaluation loop

1. Review evidence sufficiency independently of fit. Evaluate fit against the guide only when assessable. Exclude unavailable fit from numeric fit comparisons.
2. Sample cases from both direct bands alongside evidence gaps and middle-band cases. This retrospective sample would help detect errors that assistant corrections alone cannot reveal. It would add no routine assistant step.
3. Test candidate evidence cutoffs separately from the proposed 0.3 and 0.8 fit boundaries offline on the same reviewed examples. Compare missed issues and assistant workload by band.
4. Seek human approval before adopting any change. No candidate threshold is approved by this proposal.

## Acceptance examples and verification plan

- Under the proposal, a case with sufficient evidence and 0.5 fit has a corrected building value and a mandatory referral. Verify the original signals, source correction and human rationale remain distinguishable.
- An unflagged case with sufficient evidence and 0.9 fit would go directly to underwriting. Verify its decision is available without fabricating assistant feedback or treating the outcome as a fit label.
- When an assistant supplies a missing schedule, preserve the initial unavailable fit separately from any later assessment. Never replace it with zero.
- Repeat the boundary examples after recording feedback. Confirm routing stays unchanged.

## Open questions

Which evidence cutoff should be evaluated? What evidence establishes an error? Who would review candidate changes?

## Version 0 status

The original comment is preserved. Optional feedback text is separate. The offline baseline records selected outcome term frequencies. Historical agreement is a diagnostic, not an independent accuracy claim. See the [backend verification report](../version-zero/README.md).
