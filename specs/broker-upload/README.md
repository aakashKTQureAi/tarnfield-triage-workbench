# Broker upload and draft review

POC decision · [Project owner direction](../../PRD.md#provisional-mvp-decision)

## User need

Brokers need to find omissions and reconcile discrepancies before handing a submission to underwriting.

## Scope and behavior

Show a [Submission category picker](../broker-template/README.md#submission-category) alongside coverage in the [broker draft](../../wireframes/broker-draft.svg). Always allow Other. Preserve the selection when files are replaced or rechecked. The example shows a broker who chose Other, without setting a default.

The portal is the only intake channel. After [sign-in](../broker-authentication/README.md), the broker starts a draft with the [required template fields](../broker-template/README.md) and can confirm extracted data instead of retyping it. The broker uploads PDFs, Excel files and scans for one draft. Read the files, list missing documents and show conflicting values side by side with each source. Let the broker add or replace files and rerun checks before submission. During drafting, the broker sees their own data and validation feedback. After submission, show [case status](../broker-status/README.md) for that broker’s own cases. Keep underwriting rules, risk assessments and recommendations private throughout.

## Acceptance example

- Upload an application listing $2M and a schedule listing $3M for the same building. Omit the requested claims history. Show both amounts with source labels and identify the missing claims history. Do not select a winner.
- Block submission until the broker confirms the correct building value. Retain both sources. Recheck and allow submission with the missing-history warning if all required fields are complete.
- Submit the corrected set once. Staff review one case in the [internal panel](../intake/README.md). Show the warning immediately to the assigned underwriter and during assistant preparation. During assistant review, a newly discovered [value conflict](../building-value-conflicts/README.md) can be clarified by an underwriting assistant with the broker. The [alerts](../notifications/README.md) direct the broker back to the same portal case.

## System impact and verification plan

Follow the [workflow](../../workflow.excalidraw). Inspect broker screens and returned data before and after recheck for private underwriting information. Under the [assignment rule](../assignment/README.md), verify no turn during drafting and one on submission. Submit a second portal draft and verify it receives the next turn.

## Open questions

How should the portal present multiple warnings for the same document?

## Version 0 status

File bytes and versions are stored in PostgreSQL. Tests verified Excel upload and replacement, image and PDF detection and malformed file rejection. See the [backend verification report](../version-zero/README.md).

The draft checklist updates as the broker types or changes coverage. A blank building value can be filled by an unambiguous amount found in the uploaded evidence. See the [autofill spec](../broker-autofill/README.md). Each additional building has its own editable row for address, use, insured value and optional contents. Live feedback identifies missing or invalid entries in that row. Brokers can add or remove rows before saving. Saving an incomplete draft is still available when its draft fields and entered building rows are valid. Verified in Chrome.

## Draft recovery

Broker form edits auto-save in the current browser tab. Refreshing restores text, choices and building rows for the same broker and draft version. A newer server version takes precedence. Files become durable after Save draft and check files. Unsaved edits are intended for recovery within the same tab.

Chrome verified refresh recovery on both a new form with an incomplete building and an existing draft with edited notes.
