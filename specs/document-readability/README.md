# Document readability before submission

**Status** — Owner-confirmed. Version 0 shows warnings after the draft upload is checked. Automatic checking on file selection and partial-page detection are pending.

**PRD** — [Broker upload and evidence checks](../../PRD.md#document-readability-and-agent-follow-up)

## User need

A broker needs to know which uploaded document is unclear while there is still time to supply a better copy.

## Behavior

Check supported documents during draft upload and display a file-specific warning immediately when a check finds unclear or incomplete extraction. Name affected pages when known. Ask for a clearer copy and explain that an underwriting assistant might request one later. Allow the broker to continue when readability is the only issue. Required fields, upload limits and unresolved building value conflicts keep their existing rules.

On submission, keep all uploaded evidence, the readability warnings and the original versions available to the assigned staff. Underwriting assistants reviewing a flagged case see every attachment in that case. A clearer replacement supersedes the active version while preserving the original.

## Verification

A synthetic unreadable PDF was uploaded and checked on a draft. The broker saw the warning and replacement action before submitting. Submission succeeded, the broker warning persisted, and the assistant could see both the unclear PDF and the companion schedule. The response used server-rendered templates. Selection-time checks and warnings for individual unreadable pages remain to be tested.

## System impact

Use the [intake flow](../intake/README.md) and [system diagram](../../system.excalidraw). Proposed backend contract returns broker-safe per-file readability and affected page numbers while retaining evidence versions. The project owner implements the upload check and detection changes. Keep private assessment data outside the broker response.

### Backend handoff

Extend the PDF reader in `server/extract.py` to track pages without usable text. Preserve page numbers separately from the text prefix, including cases with some readable pages. In `server/documents.py`, store the result as `facts.unreadable_pages` alongside the existing unreadable flag. The broker template already accepts that list. Make `server/assessment.py` flag active documents with unreadable pages even when their other pages are readable. Keep these flags separate from submission validation.

For selection-time checks, add an authenticated draft upload action. Accept supported files while a broker is still filling out the draft and reuse the existing checks and size limits. Save each version once and return only the file name, safe readability status and affected pages. Use an upload identifier so a retry or final submit cannot attach the same file twice. Preserve assignments and audit history.
