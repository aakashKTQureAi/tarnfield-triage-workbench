# Submission intake and review readiness

Proposed · [Client brief and discovery](../../PRD.md#client-discovery) · Q1–Q3, December 28, 2026

## User need

Assistants need to spot missing evidence and conflicting insured values before relying on a submission.

## Scope and proposed behavior

In the portal, a broker can [upload, correct and recheck a draft](../broker-upload/README.md) before submitting PDFs, Excel files and scans together. Apply the [broker template](../broker-template/README.md) before final submission. A successful submission creates one case for staff review.

Under the [provisional MVP decision](../../PRD.md#provisional-mvp-decision), one panel shows one submission at a time. Agents prepare every file. Any [AI review flag](../assistant-flags/README.md) requires assistant review after submission. For unflagged cases, the [proposed routing](../review-routing/README.md) adds assistant review for material evidence gaps or middle-band guideline fit. Human underwriters retain the decision to quote, decline or refer.

Agents prepare an application and broker schedule for review. Flag [building value conflicts](../building-value-conflicts/README.md) side by side with both sources so the underwriting assistant can request clarification on flagged cases. Check the requested claims period and issue date. Version 0 sends [broker alerts](../notifications/README.md) when the assistant requests details. [Agent-led follow-up](../agent-follow-up/README.md) is planned.

## Acceptance criteria

- Staff review the submitted files together in one panel.
- A submitted multi-file batch creates one submission with all selected files and advances the underwriter rotation exactly once.
- Show one submission at a time. In the sidebar, separate workspace destinations from submission links and group visible cases by stage. Give each populated stage its own bordered block and count. Inset the stage blocks under Submissions and give case cards a smaller, consistent gap within each block. Show the title, short case ID and a text status badge on each case card. Highlight the current destination with a color accent and mark it as current for assistive technology.
- Keep both internal signals visible to assistants, the assigned underwriter and authorized higher-level reviewers through escalation. Distinguish unavailable fit from numeric zero.
- At submission, show every outstanding warning to the assigned underwriter without waiting for assistant review. Surface the same warnings to the assistant for preparation.
- Given newly discovered differing values on the application and schedule, show both with their sources and leave the discrepancy unresolved pending broker confirmation.
- Given missing building details or claims history shorter than five years or issued over 90 days ago, identify the specific gap. Distinguish a gap from an underwriting decision.

## Verification plan

In the broker portal, act as a broker and upload a PDF, an Excel schedule and a scan together. Recheck and submit the draft, then switch to staff review. Verify all three belong to one case assigned to A. Submit a separate draft through the portal and verify the new case goes to B in an A/B/C rotation. Confirm that each panel view contains only that submission’s evidence and offers no queue or manual assignment controls.

Use synthetic PDFs, spreadsheets and a scan. Compare the displayed values with the originals, including conflicting values and claims issued 90 and 91 days ago.

## System impact and open questions

See the [system diagram](../../system.excalidraw). The MVP uses [round robin](../assignment/README.md) for new cases. The portal follow-up keeps replies on the existing case. Tarnfield’s actual assignment method is unknown. How should assistants record the resolution of each flag?

## Version 0 status

The backend reads bounded document content and source references. Real OCR quality requires provider testing. Scanned documents without vision are flagged. See the [backend verification report](../version-zero/README.md).

Evidence details show extracted findings and source references first. The raw text excerpt opens separately. Original file links remain available.

## Document formats

The project owner chose PDF and PNG or JPEG images for the current document increment. Searchable PDFs are read locally. Unreadable scanned PDFs receive a [pre-submission replacement warning](../document-readability/README.md) and remain attached if the broker submits. Eligible PNG and JPEG scans can be sent to Gemma. Word formats are deferred. Existing Excel broker schedules remain supported.
