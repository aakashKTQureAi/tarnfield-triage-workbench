# Broker case status

[Project owner decision](../../PRD.md#broker-case-status) · Visibility, status labels and transitions agreed for the POC.

## User need

Brokers need to know whether their submission has been assigned, how it is progressing and when they need to respond.

## Scope and agreed behavior

Show progress only for the [signed-in broker](../broker-authentication/README.md)’s own cases. Keep evidence confidence, guideline fit, underwriting rules, risk assessments, recommendations and internal notes out of broker screens and responses. Omit staff names and decision outcomes pending an explicit disclosure decision.

| Event | Broker status |
| --- | --- |
| [Portal submission](../broker-upload/README.md) accepted | Submitted |
| [Assignment](../assignment/README.md) completed | Assigned |
| Staff begin review | Under review |
| Assistant flags a request and triggers [both alerts](../notifications/README.md) | Action needed |
| Broker replies on the same case | Under review |
| Human records a decision | Decision made |

## Acceptance criteria

- If assignment is immediate, the timeline still shows submission and assignment in order.
- A [clarification request](../building-value-conflicts/README.md) shows the broker-facing question. A reply preserves the case and owner without advancing the rotation.
- An agent recommendation alone cannot trigger Decision made. The status does not reveal the outcome.

## System impact and verification plan

Follow the [workflow](../../workflow.excalidraw) with two brokers and separate cases. Check the timeline after each event, including a question and reply. Confirm neither broker can view the other’s case, including through a direct case link. Inspect broker-visible data for internal details. No implementation has been tested.

## Open questions

What should a broker see while a referred case awaits further review? Should any names or outcomes ever be disclosed?
