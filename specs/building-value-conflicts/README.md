# Building value conflicts

POC decision · [Project owner direction](../../PRD.md#building-value-conflicts) · [Client discovery](../../PRD.md#client-discovery), Q2–Q3

## User need

The client identifies an incorrect insured value as the most serious error. Underwriting assistants need to see disagreements between sources and ask the broker which value is correct.

## Scope and behavior

During [broker draft review](../broker-upload/README.md), show both sourced amounts and allow correction and recheck without disclosing underwriting information. Block submission until the broker explicitly confirms the correct value. Retain both original values, sources and the confirmation. During [staff intake](../intake/README.md), compare values for the same building. Flag disagreements explicitly in the single-case panel. Keep both sources side by side with any prior confirmation. Treat newly discovered disagreements as unresolved until confirmed. Never silently select a value or use either as confirmed in an authority check.

## Acceptance example

Given two documents for the same building, the panel flags **Building value mismatch** and shows both sources together.

| Application PDF | Broker schedule spreadsheet |
| --- | --- |
| $2,000,000 | $3,000,000 |

- Neither amount is preselected or treated as confirmed.
- Confirming $3M clears the block and retains the $2M source. If new evidence conflicts during [assistant review](../review-routing/README.md), the underwriting assistant can ask which amount is correct. Flagging the request triggers [both alerts](../notifications/README.md). Keep the question on the existing portal case.
- The reply stays on the existing case with both original sources and consumes no new assignment turn.

## System impact and verification plan

Follow the [clarification loop](../../workflow.excalidraw) with the example above in a portal draft. For post-submission testing, use a case where staff discover the mismatch during review. Reverse the file order and verify neither source wins automatically. Simulate a reply confirming $3M and check that the original evidence and case owner remain intact. Repeat with equal values and expect no mismatch.

## Open questions

How should the assistant draft the clarification request? Is approval required, and if so, who approves it?

## Version 0 status

Tests covered provisional values, confirmation, conflicting entered values and replacement. Match documents manually for complex multi-location schedules. See the [backend verification report](../version-zero/README.md).

## Confirmed amounts in assessment · 31 December 2026

**Status** — Implemented locally following the owner's request to repair the hosted findings. The initial live regression run completed the workflow but the model still disputed a confirmed amount. Keep every original file and sourced amount available in the record. For a single-building confirmation, identify superseded standalone building-value rows as resolved in scoring excerpts. Preserve revised documents and mixed-content rows. A new discrepancy must remain visible. Validate with the [live review workflows](../review-routing/README.md).
