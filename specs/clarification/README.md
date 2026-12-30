# Clarification history

[Confirmed POC requirement](../../PRD.md#write-once-audit-log) · One case and one audit timeline across all rounds.

## User need

Assistants and underwriters need original evidence alongside revisions. An authorized [Auditor](../auditor/README.md) needs to reconstruct each review in one place.

## Behavior

Append each assistant request, broker reply and reassessment to the original [case history](../audit/README.md). Keep [portal status and alerts](../notifications/README.md) tied to that case. Preserve original files and stable references to every revision. Record the evidence versions used, findings and model advice or abstention at each assessment. No round creates another case or advances [assignment](../assignment/README.md).

## Two-round acceptance example

Use synthetic cases with rotation A, B, C and no intervening submissions.

| Event | Expected history for case C1 |
| --- | --- |
| Submission | Assign A once. Retain schedule v1, stale claims report v1 and initial assessment. |
| Request 1 | Assistant requests current claims history. Show Action needed. |
| Reply 1 | Append the broker reply and claims report v2. Preserve v1. Restore Under review. |
| Reassessment 1 | Cite claims v2 and schedule v1. Record a new discrepancy in building use. |
| Request 2 | Assistant asks the broker to confirm building use. Show Action needed again. |
| Reply 2 | Append the explanation and schedule v2. Preserve v1. Restore Under review. |
| Reassessment 2 | Cite both v2 files. Retain prior findings alongside the new assessment. |
| Decision | Assume an eligible risk within A’s authority. A records a quote, terms and rationale. Decision made hides the outcome. |
| Release | A reviews the message and clicks Send. Append the release separately. |

## Verification plan

Verify all nine stages appear on C1 in order. Retrieve original files and both revisions. Confirm A still owns C1 and the next new case goes to B. Verify edits and deletions are denied even for System Admin. Corrections append a linked event with actor, time and reason.

## Open questions

How should the timeline group repeated exchanges? Export and audit scope selection remain open.

## Version 0 status

Integration checks exercised question, reply, reassessment, verification and referral against a single submission ID. See the [backend verification report](../version-zero/README.md).

Follow-up notifications for [outstanding requests](../broker-reminders/README.md) stay on this timeline. Pause once the broker has replied and stop when the request is resolved, withdrawn or the case closes.
