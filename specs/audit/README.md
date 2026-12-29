# Decision evidence and policy handoff

Required audit history and Send-triggered policy handoff · [Client brief and discovery](../../PRD.md#client-discovery) · Q5, December 28, 2026

## User need

Reviewers need to reconstruct what was known and why a person made a decision.

## Scope and proposed behavior

Preserve the evidence used in the [decision panel](../decision-panel/README.md), including warnings and assistant findings when available. Retain the structured inputs and citations independently of the generated prose. Record the model recommendation and its reasons separately from the authorized human decision, decision-maker and rationale for each submission. The existing policy system uses free-text notes and supports create and read operations. Any demo handoff contract is provisional.

For [scoring feedback](../scoring-feedback/README.md), distinguish the initial evidence confidence and guideline fit (including unavailable fit), any assistant correction and the underwriter’s decision and rationale. Preserve their order and authorship.

Keep the underwriter’s free-text rationale verbatim. For a contested case, retain the challenge even if the final outcome agrees with the recommendation. Preserve an explicit abstention when applicable. Link the [review example](../review-dataset/README.md) to the evidence and decision record. AI-derived feedback must never replace the original comment.

## Required decision record

Automatically capture the acting underwriter, decision time and original model recommendation or abstention for each disposition, including referrals. Preserve the [required decision data](../../PRD.md#required-decision-data), evidence-based rationale and verbatim override comment. One sufficient comment can serve both purposes. Keep assistant findings separate. The decision timestamp is required regardless of whether a release occurs.

## Write-once history

[Confirmed requirement](../../PRD.md#write-once-audit-log) · Only authorized system processes can append new audit events. No portal role can edit or delete events, including System Admin. Changing current case data or access permissions cannot rewrite prior records.

**Correction design detail.** Append a correction with a reference to the original event, corrected information, actor, timestamp and reason. Keep both events. Pin each decision to its evidence snapshot or stable document-version references so a later file replacement cannot change the historical view.

Under the [proposed Auditor permissions](../auditor/README.md), present this chronology only for cases within the assigned scope.

## Single case history

Append submission, assignment, every [clarification round](../clarification/README.md), reassessment, referral or final decision and any release to one case timeline. Each request and reply retains the responsible actor and time. Preserve evidence references and assessment results at each step. A later correction cannot replace the original. Repeated exchanges keep the case and assigned owner unchanged and never advance the rotation. Show the entire chronology to authorized auditors without exposing internal history to brokers.

## Policy handoff history

Preserve the permanent case and append-only audit history independently of the [pending handoff](../policy-handoff/README.md). On explicit Send, record release and policy delivery separately. Append attempts, uncertain results, reconciliation and confirmation with the external record reference when available. A pending or failed policy operation cannot undo broker release. Cleanup must leave the case and audit history intact.

## Proposed release audit

Record the human decision time separately from the [broker release](../broker-outcome/README.md). Capture the sender, release time and exact reviewed message when sent. An unsent decision has no release timestamp. A referral records the human action without a final outcome release. Do not treat a policy-system handoff as a broker send.

## Escalation history

Append each recorded review to the original case timeline as its own event with reviewer, authority at that time, timestamp, decision, destination if referred, verbatim rationale and notes, and any reviewer-added documents or stable evidence versions. Derive the current authorized outcome without rewriting prior events. Verify TF-1076 shows Reed’s schedule and Chen’s valuation on their respective rows and no release until Send.

## Acceptance criteria

- Test edit and delete as Broker, Underwriting Assistant, Underwriter, System Admin and Auditor. Deny every attempt and preserve the original event. Reject unauthorized appends.
- Have an authorized system process append a correction to a case with a revised schedule. Verify one new event links to the original with actor, time and reason. Check the original event and schedule version remain unchanged and retrievable at the earlier decision time.
- Given a sampled submission, a reviewer can reconstruct the information used, recommendation, person, outcome and reason.
- When a person chooses a different outcome, retain the original recommendation and its reasons alongside the human decision and rationale. The same evidence requirements apply when both outcomes match.

## Verification plan

Walk through matching and differing decisions. Inspect each record independently. If a handoff is demonstrated, read the created record back from a stand-in.

## System impact and open questions

See the [system diagram](../../system.excalidraw). Which fields should cross the API? When should confirmed delivery work items be cleaned up?

## Version 0 status

Database checks rejected update and delete against originals and events. The release test confirmed a separately attributed audit event. See the [backend verification report](../version-zero/README.md).
