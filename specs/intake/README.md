# Submission intake and review readiness

Proposed · [Client brief and discovery](../../PRD.md#client-discovery) · Q1–Q3, December 28, 2026

## User need

Assistants need to spot missing evidence and conflicting insured values before relying on a submission.

## Scope and proposed behavior

For the proof of concept, an assistant manually uploads the broker’s PDFs, Excel files and scans together as one submission. Inbox access is uncertain, so the POC requires no mailbox connection and excludes direct email integration.

Under the [provisional MVP decision](../../PRD.md#provisional-mvp-decision), one panel shows one submission at a time. Assistants prepare the file with agent support. Human underwriters retain the decision to quote, decline or refer.

Agents prepare an application and broker schedule for review. Show the sources of building values and flag disagreements for staff to clarify with the broker. Check the requested claims period and issue date. No automatic broker contact is assumed.

## Acceptance criteria

- A multi-file upload creates one submission with all selected files and advances the underwriter rotation exactly once.
- Show only the current submission in the panel, with no queue or manual assignment controls.
- Given differing values on the application and schedule, show both with their sources and leave the discrepancy unresolved pending broker confirmation.
- Given missing building details or claims history shorter than five years or issued over 90 days ago, identify the specific gap. Distinguish a gap from an underwriting decision.

## Verification plan

With no inbox connected, upload a PDF, an Excel schedule and a scan together. Verify all three belong to one case assigned to A. Upload a separate submission and verify it goes to B in an A/B/C rotation. Confirm that each panel view contains only that submission’s evidence and offers no queue or manual assignment controls.

Use synthetic PDFs, spreadsheets and a scan. Compare the displayed values with the originals, including conflicting values and claims issued 90 and 91 days ago. No implementation has been tested.

## System impact and open questions

See the [system diagram](../../system.excalidraw). The MVP uses [round robin](../assignment/README.md) for new cases. Broker replies continue the existing case. Tarnfield’s actual assignment method is unknown. Which gaps block review for each line? How should unreadable scans and broker replies be handled?
