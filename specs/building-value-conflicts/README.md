# Building value conflicts

POC decision · [Project owner direction](../../PRD.md#building-value-conflicts) · [Client discovery](../../PRD.md#client-discovery), Q2–Q3

## User need

The client identifies an incorrect insured value as the most serious error. Underwriting assistants need to see disagreements between sources and ask the broker which value is correct.

## Scope and behavior

During [broker draft review](../broker-upload/README.md), show both sourced amounts and allow correction and recheck without disclosing underwriting information. After submission through either [intake path](../intake/README.md), compare values for the same building. Flag disagreements explicitly in the single-case panel. Keep both source values visible side by side and unresolved pending broker confirmation. Never silently select a value or use either as confirmed in an authority check.

## Acceptance example

Given two documents for the same building, the panel flags **Building value mismatch** and shows both sources together.

| Application PDF | Broker schedule spreadsheet |
| --- | --- |
| $2,000,000 | $3,000,000 |

- Neither amount is preselected or treated as confirmed.
- After submission, the underwriting assistant can ask which amount is correct via [simulated email](../simulated-email/README.md). No external message is sent.
- The reply stays on the existing case with both original sources and consumes no new assignment turn.

## System impact and verification plan

Follow the [clarification loop](../../workflow.excalidraw) with the example above through simulated email and, if unresolved conflicts may be submitted, through broker upload. Reverse the file order and verify neither source wins automatically. Simulate a reply confirming $3M and check that the original evidence and case owner remain intact. Repeat with equal values and expect no mismatch. No implementation has been tested.

## Open questions

How should the assistant draft the clarification request? Is approval required, and if so, who approves it?
