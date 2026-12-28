# Round-robin assignment

Provisional MVP choice · [Project owner decision](../../PRD.md#provisional-mvp-decision)

## User need

Give each new submission an initial underwriter without requiring staff to manage a queue.

## Scope and behavior

For each new [broker submission](../broker-upload/README.md) or [simulated email submission](../simulated-email/README.md), advance one shared rotation exactly once regardless of attachment count. After the last underwriter, return to the first. The [single-case panel](../intake/README.md) has no queue or manual assignment controls. Assistants still prepare the file. A human decides whether to quote, decline or refer under the [authority rules](../triage/README.md).

**Proposed timing.** Only final broker submission triggers manual-path assignment. The simulated email path triggers assignment automatically on arrival.

## Proposed acceptance criteria

- Draft uploads, corrections and rechecks leave the rotation unchanged.
- With a fixed rotation starting at A, four new submissions go to A, B, C and A in order.
- Reopening a case or receiving a broker clarification does not consume another turn.
- Assignment to an underwriter cannot authorize a quote above their limit. Guide exceptions still require human referral.

## System impact and verification plan

The [workflow](../../workflow.excalidraw) places assignment after either intake path and before preparation. Alternate finalized broker submissions and simulated emails across four cases with three underwriters. Insert a broker reply between cases two and three and confirm case three still goes to C. Include a $12M risk assigned to a standard underwriter and a guide exception below $10M. Verify senior quote authority for the first and mandatory referral for the second. No implementation has been tested.

## Open questions

Tarnfield’s actual distribution method is unknown. How should the rotation handle absences, roster changes or an empty roster?
