# Broker draft autofill

**Status** — Building-value autofill implemented. Upload-first frontend prepared. The endpoint must opt in after backend extraction and file-only draft creation are implemented.
**Source** — Project owner asked for upload evidence to fill broker forms automatically.
**PRD** — [Broker submission template](../../PRD.md#broker-submission-template)

## User need

A broker who already has an application and supporting evidence should be able to review extracted data and enter only missing details.

## Scope and behavior

- Selecting files starts processing using the draft-save action before the broker reviews any values. Show that the documents are being read. Keep a manual save button.
- In the initial slice, after Save draft and check files, fill an empty primary property building value when active evidence gives exactly one distinct amount and the draft has no additional building rows. Show source filenames next to the field. The broker can edit the value and review it before submission.
- Preserve any existing entry and show competing sources through Submission check. Do not auto-confirm a conflict. Only active evidence can supply values. Selecting a source copies its amount into Building value. A legacy blank autosave yields to a newly available suggestion. An intentional clear after the suggestion is visible is preserved on refresh.
- Extend extraction to legal business name, address, locations, operations, explicitly stated coverage and start date, and line-specific fields such as contents value, liability limits and applicable exposure. Only fill a value when it can be linked to relevant source evidence. Preserve separate building records. Keep unknown data blank and apply existing unreadable-file warnings.
- Target evidence-first intake: accept files for an owned draft before requiring legal name and start date, then resolve missing fields prior to submission. Keep profile and WhatsApp consent under broker control.

## Backend handoff

- In [extract.py](../../server/extract.py) and [documents.py](../../server/documents.py), retain original-cased, page- or row-scoped document readings and add a bounded allowlist of extraction fields to the existing facts. Avoid sending irrelevant fields to a model. Store value and source locator with each candidate.
- In [intake.py](../../server/intake.py) and [cases.py](../../server/cases.py), allow a file-only draft and split draft validation from submission validation. Keep submission validation and existing conflict confirmation server-side.
- In [views.py](../../server/views.py), pass `evidence_first=True` for new and existing broker drafts once the upload endpoint accepts incomplete drafts. The form sends the existing `op=draft` request immediately on file selection. Keep the existing ownership and version checks. Persist the normalized field values in the existing draft keys and their display provenance in `s.autofilled` as a list of `{label, file, source}` objects. Exclude obsolete versions and internal assessments. Never treat a suggestion as consent or automatically resolve disagreement.

## Acceptance criteria

- A readable PDF with one clear building amount fills a blank amount after checking files and names the source.
- Existing manual amounts are kept. Differing sources leave an empty amount blank and visible for reconciliation.
- Once wider extraction is wired, a readable application fills the other supported blanks, and an unreadable scan prompts for replacement. Submission stays gated by the existing required fields and conflict confirmation.

## System impact and verification

See the [editable system diagram](../../system.excalidraw) and [broker upload spec](../broker-upload/README.md). The real PDF upload route was tested with an empty field, a manual amount and competing PDF/XLSX evidence. The upload-first control tests cover both backend opt-in modes. All 93 tests and type checks passed. Chrome also verified legacy blank recovery, intentional clears, and reselecting the source amount.

## Open questions

The presentation for non-building disagreements and the extraction coverage of scanned PDFs remain open.
