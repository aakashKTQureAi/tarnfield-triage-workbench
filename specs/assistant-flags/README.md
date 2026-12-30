# AI flags for assistant review

[Approved POC design](../../PRD.md#post-submission-ai-flags) · Project owner decision

## Case labels

Authorized assistants and standard, senior and CUO underwriters can create and apply multiple [reusable case labels](../case-labels/README.md). Check case scope on the server. Adding metadata never grants editing access to a review row or permission to train.

The assistant sees an [editable AI draft](../staff-form-drafts/README.md) of supported findings and suggested broker questions. The assistant explicitly verifies findings or sends a clarification. Changes submitted by the assistant become attributed review candidates.

## User need

Underwriting assistants need to see what requires investigation, where the issue came from and what to check next.

## Scope and behavior

Check submitted cases for all five categories below. Show each issue in the internal single-case panel with a reason, a source reference or explicit evidence gap, and a suggested verification step or broker question. Surface all applicable flags together. Preserve the assigned underwriter’s immediate access to [submission warnings](../broker-template/README.md).

A flag requires assistant review even when the proposed [fit bands](../review-routing/README.md) would otherwise bypass it. Do not infer low fit from a gap. Neither a flag nor a suggestion sends a message. In Version 0, only an assistant request triggers [alerts](../notifications/README.md) and Action needed. The broker replies on the existing case. Human underwriting, authority limits and mandatory referrals remain in force.

## Shared case permissions

Assistants can edit their own open findings and clarification drafts. Show authorized underwriter work as read-only. The server rejects cross-role changes and deletions and protects finalized records under the [shared case rules](../access/README.md#shared-case-record).

## Acceptance examples

These are synthetic fixtures. The guide example is illustrative.

| Flag | Issue and evidence to show | Suggested check or question |
| --- | --- | --- |
| Claims history | Missing report, a year absent from the five-year period, or a report issued 91 days ago. Identify the missing period or cite the report date on page 1. | Request a current report covering the missing period. |
| Readability or extraction | The occupancy entry on scan page 2 is illegible, or extraction cannot distinguish two readings. | Inspect the original and request a clearer copy if needed. |
| Residual discrepancy | After submission, a supplemental schedule lists a different building use in row 8 from application page 3. | Compare both sources for the same location and ask the broker to confirm its use. |
| Unusual detail | Loss report page 4 lists a prior fire. No repair explanation appears in the submission. | Ask what was repaired and when, without assuming damage remains. |
| Guideline applicability | The operations description on application page 2 spans two categories in the demo guide. Cite both relevant guide entries. | Verify which activity predominates and ask the broker for the activity breakdown if unclear. |

## Verification plan

- Exercise each example at fit 0.1 and 0.9 when assessable. Both require assistant review. With unavailable fit, retain the flag without inventing a numeric value.
- Combine a stale report and an unreadable scan. Verify both explanations and suggested actions appear, ownership stays unchanged and no broker alert fires automatically.
- A complete five-year report issued exactly 90 days ago raises no age flag. At 91 days, allow submission and require assistant review.
- An unresolved [building value conflict](../building-value-conflicts/README.md) still blocks the draft. A confirmed discrepancy with retained sources alone must not trigger a fresh flag unless evidence remains inconsistent.
- Verify an uncertain guide match prompts investigation while a known exception still follows [mandatory referral](../triage/README.md).

## System impact and open questions

See the [workflow](../../workflow.excalidraw). How should reviewers record resolution or dismiss an incorrect flag?

## Version 0 status

Offline checks cover claims dates, unreadable material, revised values and an unexplained fire pattern. Optional model flags use a provider contract test. Accuracy on live model submissions remains unverified. See the [backend verification report](../version-zero/README.md).
