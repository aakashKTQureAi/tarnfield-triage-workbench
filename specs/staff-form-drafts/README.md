# AI-prefilled staff forms

**Status** — Confirmed requirement. Implementation pending.
**Source** — Project owner discussion.
**PRD** — [AI-prefilled staff forms](../../PRD.md#ai-prefilled-staff-forms)

## User need

Underwriting assistants and underwriters need editable, evidence-backed forms ready to review. Submitted edits should provide examples for testing and improving future drafts.

## Scope

Prepare internal form drafts using the case evidence, clarification replies, model assessment and applicable guide. Drafting follows existing role permissions, routing and explicit human actions.

## Behavior

- For assistant review, draft findings and suggested broker questions from flags and cited evidence. Let the assistant edit and choose whether to verify or send a question.
- For authorized underwriting review, prefill supported coverage, evidence references and suggested decision details. Clearly show model advice and draft text. Leave unsupported fields blank. Quote amounts require approved rating inputs or recorded terms. The human supplies their own verification and justification when required.
- Preserve in-progress staff edits on refresh and reassessment. If new evidence makes the original suggestions stale, surface the change and let the reviewer explicitly load a new draft. If AI is unavailable, open the manual form.
- On a successful explicit staff action, capture additions, replacements and removals against that reviewer’s original suggestion. Store both versions, case and evidence references, reviewer and role, action time, and model or prompt version when available. Keep capture private and linked to the case. As a proposed design, save capture alongside the human action and deduplicate retries. Ignore abandoned edits.
- Route captured changes to [curated review](../review-dataset/README.md). An authorized reviewer may approve an example for an appropriate evaluation or training task. Reserve held-out evaluation cases from training, including other examples from the same case. Training requires explicit selection and start. Draft generation, approval and submission leave model deployment unchanged.

## Acceptance criteria

- Assistant changes a draft question about claims history and clicks Request broker details. Verify exactly the edited question is sent, and the candidate retains both versions and source references. A discarded draft sends nothing and creates no candidate.
- Underwriter changes only an evidence reference, leaves the suggested outcome unchanged and records the decision. Retain the edit as a candidate. Verify the broker sees the outcome only after explicit release.
- Add a value to a blank field and clear a suggested field that is optional for the chosen action. Verify before and after values distinguish additions from removals. Retry the form action and verify one captured change set.
- Simulate missing rating data and provider failure. Unsupported premium remains blank, and the manual form can still be completed. A suggested quote above the reviewer’s authority remains subject to referral.
- Reassess after new broker evidence while a staff draft is edited. The edit survives and the case indicates that new evidence is available. Senior reviewers get their own draft and cannot change earlier review rows.
- Approve an assistant-only example for evaluation without a final decision. Reserve it as a holdout and verify the case cannot enter the training selection. Unreviewed examples are unavailable for training.

## System impact and backend handoff

1. In [analysis.py](../../server/analysis.py), add a separate structured draft generation entry point using the existing provider wrapper. Validate supported fields and sources. Return an empty draft when the provider cannot supply a valid result. Keep provider output independent of routing and disposition.
2. In [views.py](../../server/views.py), expose the stored versioned draft to the authorized reviewer only. Bind it to their role, case and evidence version so the frontend can prefill and show provenance and staleness.
3. In [clarify.py](../../server/clarify.py) and [decision.py](../../server/decision.py), compare the validated submitted fields against the server-held draft after permission and action checks. Capture the change with the successful action. Keep it separate from the original audit entries and the recorded human outcome.
4. Extend [training.py](../../server/training.py) and the authorized dataset review path to accept draft-change candidates, check eligibility by task, and exclude held-out case IDs from training selections. See the [editable architecture](../../system.excalidraw).

## Verification

The existing forms show assessment results and accept manual staff input. AI-prefill and change capture are pending. Once the backend contract is implemented, add unit tests for field comparison and authorization, integration tests for persistence and retry, and browser tests for prefill, manual fallback and explicit actions.

## Open questions and decisions

Confirmed by the project owner. Both staff roles get editable drafts, and saved changes become review candidates. The exact quote-rating source and which fields are eligible for automatic drafting beyond those listed remain open.
