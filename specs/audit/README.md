# Decision evidence and policy handoff

Proposed · [Client brief and discovery](../../PRD.md#client-discovery) · Q5, December 28, 2026

## User need

Reviewers need to reconstruct what was known and why a person made a decision.

## Scope and proposed behavior

Preserve the evidence used in the [decision panel](../decision-panel/README.md), including warnings and assistant findings when available. Retain the structured inputs and citations independently of the generated prose. Record the model recommendation and its reasons separately from the authorized human decision, decision-maker and rationale for each submission. The existing policy system uses free-text notes and supports create and read operations. Any demo handoff contract is provisional.

For [scoring feedback](../scoring-feedback/README.md), distinguish the initial evidence confidence and guideline fit (including unavailable fit), any assistant correction and the underwriter’s decision and rationale. Preserve their order and authorship.

Keep the underwriter’s free-text rationale verbatim. For a contested case, retain the challenge even if the final outcome agrees with the recommendation. Preserve an explicit abstention when applicable. Link the [review example](../review-dataset/README.md) to the evidence and decision record. AI-derived feedback must never replace the original comment.

## Required decision record

Automatically capture the acting underwriter, decision time and original model recommendation or abstention for each disposition, including referrals. Preserve the [required decision data](../../PRD.md#required-decision-data), evidence-based rationale and verbatim override comment. One sufficient comment can serve both purposes. Keep assistant findings separate. The decision timestamp is required regardless of whether a release occurs.

## Proposed release audit

Record the human decision time separately from the [broker release](../broker-outcome/README.md). Capture the sender, release time and exact reviewed message when sent. An unsent decision has no release timestamp. A referral records the human action without a final outcome release. Do not treat a policy-system handoff as a broker send.

## Acceptance criteria

- Given a sampled submission, a reviewer can reconstruct the information used, recommendation, person, outcome and reason.
- When a person chooses a different outcome, retain the original recommendation and its reasons alongside the human decision and rationale. The same evidence requirements apply when both outcomes match.

## Verification plan

Walk through matching and differing decisions. Inspect each record independently. If a handoff is demonstrated, read the created record back from a stand-in. No implementation has been tested.

## System impact and open questions

See the [system diagram](../../system.excalidraw). Which fields should cross the API, and when?  No retention period was specified.
