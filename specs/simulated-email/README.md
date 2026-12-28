# Simulated broker email

**Superseded.** The [broker portal](../broker-upload/README.md) is the only POC intake channel. The original proposal below is retained for history. Its behavior, acceptance criteria and verification plan are inactive.

## User need

Demonstrate automatic arrival and assignment without access to a real inbox. Keep [broker draft review](../broker-upload/README.md) available for hands-on file tests.

## Scope and behavior

A sample broker email representing a new submission automatically creates one case containing all attachments. The case enters the [shared rotation](../assignment/README.md) and follows the same preparation and human review steps as an uploaded case. An underwriting assistant can ask the simulated broker to clarify [conflicting building values](../building-value-conflicts/README.md). A simulated broker reply adds evidence to the existing case for renewed review. No live mailbox or external email delivery is involved.

## Acceptance criteria

- A new sample message containing a PDF, spreadsheet and scan produces one case and one assignment without a staff upload.
- The single-case panel shows all attachments and uses the same preparation checks as manual intake.
- A reply preserves the case and owner, adds the new evidence and consumes no rotation turn.

## System impact and verification plan

Follow the [workflow](../../workflow.excalidraw) with no mailbox connected. Deliver a sample submission to start the rotation at A. Deliver a reply correcting a building value and verify both versions remain on A’s case. Submit a separate case through broker upload and verify B receives it. No implementation has been tested.

## Open questions

How should the demo trigger sample arrivals? How should it handle unmatched replies or duplicate deliveries?
