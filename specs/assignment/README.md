# Round-robin assignment

Provisional MVP choice · [Project owner decision](../../PRD.md#provisional-mvp-decision)

## User need

Give each new submission an initial underwriter without requiring staff to manage a queue.

## Scope and behavior

On final [broker portal submission](../broker-upload/README.md), advance the rotation exactly once regardless of attachment count. At submission, immediately show all outstanding [template warnings](../broker-template/README.md) to the assigned underwriter and make them available for assistant preparation. Reflect completed assignment in the [broker’s case status](../broker-status/README.md) without identifying the underwriter. After the last underwriter, return to the first. The [single-case panel](../intake/README.md) has no queue or manual assignment controls. The [proposed review order](../review-routing/README.md) does not change ownership. A human decides whether to quote, decline or refer under the [authority rules](../triage/README.md).

## Proposed acceptance criteria

- Blocked submission attempts, draft uploads, corrections and rechecks leave the rotation unchanged.
- With a fixed rotation starting at A, four new submissions go to A, B, C and A in order.
- Reopening a case or receiving a broker clarification does not consume another turn.
- Assignment to an underwriter cannot authorize a quote above their limit. Guide exceptions still require human referral.

- In the [two-round example](../clarification/README.md), keep the owner unchanged and reserve the next turn for the next new submission.

## System impact and verification plan

The [workflow](../../workflow.excalidraw) places assignment after portal submission and before preparation. Submit four portal cases with three underwriters. Insert a broker reply between cases two and three and confirm case three still goes to C. Include a $12M risk assigned to a standard underwriter and a guide exception below $10M. Verify senior quote authority for the first and mandatory referral for the second.

## Open questions

Tarnfield’s actual distribution method is unknown. How should the rotation handle absences, roster changes or an empty roster?

## Version 0 status

PostgreSQL serializes new assignments. The integration test confirmed two successive cases rotate across two active underwriters. Clarification does not allocate another turn. See the [backend verification report](../version-zero/README.md).

The case sidebar highlights the assigned underwriter by name and shows the pending step separately. The pending step follows assistant review, broker reply, authority escalation, release and completion. Hosted brokers see progress without internal staff names. The local walkthrough shows sample names so evaluators can switch accounts. Chrome verified the sidebar in the referral walkthrough.
