# AI-prefilled staff forms

**Status** — Implemented for local Version 0 review.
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
- On a successful explicit staff action, capture additions, replacements and removals against that reviewer’s original suggestion. Store both versions, case and evidence references, reviewer and role, action time, and model or prompt version when available. Keep capture private and linked to the case. Save capture in the human action transaction. Reject repeat submissions using the saved case version. Ignore abandoned edits.
- Route captured changes to [curated review](../review-dataset/README.md). An authorized reviewer may approve an example for an appropriate evaluation or training task. Reserve held-out evaluation cases from training, including other examples from the same case. Training requires explicit selection and start. Draft generation, approval and submission leave model deployment unchanged.

Use a labeled **AI draft** callout and shade only fields populated from the draft. The shading identifies where the field started and stays visible during edits. Blank manual fields and human review and release actions keep their standard styling. In dataset review, use the same visual treatment for the original AI text.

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

## Local implementation and verification

- [Staff draft generation](../../server/staff_drafts.py) uses the configured provider at submission, broker reply, verification and escalation. Role-scoped forms render the stored snapshot. Older cases have a **Prepare AI draft** action.
- [Feedback capture](../../server/staff_feedback.py) stores submitted changes as unreviewed examples. [Offline runs](../../server/training.py) count edited fields for evaluation or save a selected staff training set. The existing decision baseline remains separate. Staff model fitting is open.
- `./run-local.sh test` passed mypy and 62 automated tests. The staff integration test covers both forms, duplicate and stale submissions, broker privacy and a case-wide holdout. Two Chrome checks passed. The mobile assistant check verified refresh recovery, restoration after a same-round case update and explicit broker release of the edited question. Both draft types produced validated live OpenRouter suggestions in a disposable database with synthetic inputs.
- Refresh restores same-version edits. Within the same review round, a changed case version shows the latest draft and offers to restore only the user's edited fields. A broker reply starts a new assistant review with a fresh draft. Local owner verification is pending.

## Open questions and decisions

Confirmed by the project owner. Both staff roles get editable drafts, and saved changes become review candidates. The exact quote-rating source and which fields are eligible for automatic drafting beyond those listed remain open.

## Reviewer correction · 31 December 2026

**Status** — Implemented locally at the project owner’s request. Hosted verification pending.

After assistant verification, give the next draft the confirmed value and finding. Exclude earlier warning and reason lists from that draft input only. Keep them on the case and preserve the original evidence for human review.

Offline suite passed. See [live workflow results](../review-routing/README.md#local-verification). Deployment is unverified.

During live verification, one $51M rationale named Senior even though the authority check required CUO. For mandatory referrals derive the editable rationale from the same server tier as the decision menu. Use the model rationale for within-authority drafts. Preserve existing decisions and reviewer edits.

The tier wording check on saved live assessment snapshots produced Senior at $12M and CUO at $51M. No new model call was used for this deterministic correction.
