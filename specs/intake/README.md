# Submission intake and review readiness

Proposed · [Client brief and discovery](../../PRD.md#client-discovery) · Q1–Q3, December 28, 2026

## User need

Assistants need to spot missing evidence and conflicting insured values before relying on a submission.

## Scope and proposed behavior

A broker can [upload, correct and recheck a draft](../broker-upload/README.md) before submitting PDFs, Excel files and scans together. Alternatively, a [simulated broker email](../simulated-email/README.md) creates a case automatically with its attachments. Once a case enters staff review, both paths use the same preparation steps without a real mailbox.

Under the [provisional MVP decision](../../PRD.md#provisional-mvp-decision), one panel shows one submission at a time. Assistants prepare the file with agent support. Human underwriters retain the decision to quote, decline or refer.

Agents prepare an application and broker schedule for review. Flag [building value conflicts](../building-value-conflicts/README.md) side by side with both sources so the underwriting assistant can request clarification. Check the requested claims period and issue date. No automatic broker contact is assumed.

## Acceptance criteria

- Staff reviewing cases from either path use the same single-case panel and apply the same evidence checks.
- A submitted multi-file batch creates one submission with all selected files and advances the underwriter rotation exactly once.
- Show only the current submission in the panel, with no queue or manual assignment controls.
- Given differing values on the application and schedule, show both with their sources and leave the discrepancy unresolved pending broker confirmation.
- Given missing building details or claims history shorter than five years or issued over 90 days ago, identify the specific gap. Distinguish a gap from an underwriting decision.

## Verification plan

With no inbox connected, act as a broker and upload a PDF, an Excel schedule and a scan together. Recheck and submit the draft, then switch to staff review. Verify all three belong to one case assigned to A. Let a simulated email deliver a new submission with the same test files and a distinct case identity. Compare the evidence checks and verify the new case goes to B in an A/B/C rotation. Confirm that each panel view contains only that submission’s evidence and offers no queue or manual assignment controls.

Use synthetic PDFs, spreadsheets and a scan. Compare the displayed values with the originals, including conflicting values and claims issued 90 and 91 days ago. No implementation has been tested.

## System impact and open questions

See the [system diagram](../../system.excalidraw). The MVP uses [round robin](../assignment/README.md) for new cases. Broker replies continue the existing case. Tarnfield’s actual assignment method is unknown. Which gaps block review for each line? How should unreadable scans and unmatched replies be handled?
