# Submission intake and review readiness

Proposed · [Client brief and discovery](../../PRD.md#client-discovery) · Q1–Q3, December 28, 2026

## User need

Assistants need to spot missing evidence and conflicting insured values before relying on a submission.

## Scope and proposed behavior

Agents prepare an application and broker schedule for review. Show the sources of building values and flag disagreements for staff to clarify with the broker. Check the requested claims period and issue date. No automatic broker contact is assumed.

## Acceptance criteria

- Given differing values on the application and schedule, show both with their sources and leave the discrepancy unresolved pending broker confirmation.
- Given missing building details or claims history shorter than five years or issued over 90 days ago, identify the specific gap. Distinguish a gap from an underwriting decision.

## Verification plan

Use synthetic PDFs, spreadsheets and a scan. Compare the displayed values with the originals, including conflicting values and claims issued 90 and 91 days ago. No implementation has been tested.

## System impact and open questions

See the [system diagram](../../system.excalidraw). Which gaps block review for each line? How should unreadable scans and broker replies be handled?
