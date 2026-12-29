# Broker case status

[Project owner decision](../../PRD.md#broker-case-status) · Visibility, status labels and transitions agreed for the POC.

## User need

Brokers need to know whether their submission has been assigned, how it is progressing and when they need to respond.

## Scope and agreed behavior

Show progress only for the [signed-in broker](../broker-authentication/README.md)’s own cases. Keep evidence confidence, guideline fit, underwriting rules, risk assessments, recommendations and internal notes out of broker screens and responses. Keep staff names private. Only the [reviewed and sent message](../broker-outcome/README.md) reveals a final outcome.

| Event | Broker status |
| --- | --- |
| [Portal submission](../broker-upload/README.md) accepted | Submitted |
| [Assignment](../assignment/README.md) completed | Assigned |
| Staff begin review | Under review |
| Assistant flags a request and triggers [both alerts](../notifications/README.md) | Action needed |
| Broker replies on the same case | Under review |
| Underwriter refers the case for escalation | Under review |
| Authorized underwriter records a final quote or decline | Decision made · Outcome hidden |
| Underwriter reviews the message and clicks Send | Decision made · Released message visible to the case’s broker |

An unavailable [policy system](../policy-handoff/README.md) does not delay the reviewed outcome after Send. Keep Decision made and the released message visible during retries without duplicate messages or status transitions.

## Acceptance criteria

- If assignment is immediate, the timeline still shows submission and assignment in order.
- A [clarification request](../building-value-conflicts/README.md) shows the broker-facing question. A reply preserves the case and owner without advancing the rotation.
- An agent recommendation alone cannot trigger Decision made. The status does not reveal the outcome.

## System impact and verification plan

Follow the [workflow](../../workflow.excalidraw) with two brokers and separate cases. Check the timeline after each event, including a question and reply. Confirm neither broker can view the other’s case, including through a direct case link. Inspect broker-visible data for internal details.

## Open questions

The [broker bell](../broker-notifications/README.md) alerts the broker after release. External outcome notification channels remain open.

## Version 0 status

The connected portal reads its status from the server. Tests verified broker isolation, questions, replies and released messages. See the [backend verification report](../version-zero/README.md).
