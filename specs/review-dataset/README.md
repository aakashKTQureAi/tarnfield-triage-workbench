# Curated review dataset

[Project owner decision](../../PRD.md#overrides-and-curated-examples) · Automatic collection, explicit training choice.

## User need

Authorized reviewers need examples of disputed advice and gaps in model coverage without treating every human outcome as a correct training label.

## Collection and provenance

Automatically capture a contested recommendation when challenged, including a final override or a challenge later withdrawn or upheld. Preserve a pending decision until the authorized underwriter acts. Separately capture a model abstention once a human underwriter makes the decision. An ordinary unchallenged agreement or a missing fit signal alone does not qualify.

Keep each example linked to its [audit record](../audit/README.md). Retain the original recommendation and reasons or explicit abstention, challenge history, evidence snapshot or stable references, human outcome, decision-maker and verbatim free-text rationale. Include source case, model version when available, event times, review status and who changed it. Keep AI-extracted feedback separate from the source. A pending record cannot train a candidate.

Also capture submitted [staff draft changes](../staff-form-drafts/README.md) as a separate reason, even when model advice is upheld. Preserve original and submitted field values and whether each change was an addition, edit or removal. Assistant examples can be reviewed for assistant tasks without a final underwriting decision. A human decision remains required for a decision example. Review and approve examples for the appropriate task before selection. Keep test holdouts separate from training selections.

Released decisions without an example enter the dataset as unreviewed. Approved examples can qualify for [similar-case advisory review](../precedent-review/README.md). Evaluation holdouts are excluded from case matching.

## Review and training

An [authorized admin or explicitly permitted stakeholder](../access/README.md) reviews individual examples. Keep unreviewed, selected and excluded examples distinct. Exclusion leaves audit history intact. Reviewers may decline training entirely. An explicit training action uses only the selected examples for that run. Record the selection and initiating reviewer. An empty selection cannot fall back to all cases.

Collection, extraction and selection cause no direct learning. No automatic training, threshold changes or deployment. Keep [evaluation without training](../insurer-onboarding/README.md) available. The training method remains open.

Authorized admins can add a de-identified search description for approved decision examples. Edits queue a fresh vector and outdated vectors are immediately ineligible. Held-out cases supply evaluation queries and stay excluded from the candidate corpus. See [hybrid case search](../hybrid-case-search/README.md).

## Automatic and manual labels

Confirmed behavior combines automatic labels, reviewer-managed categories and filtering before selection. The initial vocabulary is proposed.

- Preserve the original capture reason and source record. Show **Contested** even if the advice was upheld, or **No recommendation** for abstention with a human decision. Add **Override** only when the recorded final human outcome explicitly overrides a recommendation. A dispute alone is insufficient.
- Authorized reviewers may add or update descriptive categories such as Claims history, Valuation or Occupancy. Record the change, reviewer and time separately from source evidence. Editing categories cannot alter automatic labels, the original reason, human outcome, training target or approval.
- The Case labels filter offers automatic labels and descriptive categories, including [staff labels](../case-labels/README.md) on captured cases. Match any one of the case’s labels against the chosen category. Preserve original attribution when a reviewer updates a category. Match the chosen label **and** the date range. All categories removes only the label restriction. Apply the same selection reset rules to either filter. If editing a label would hide a selected case, confirm clearing the selection before saving or cancel the edit.

## Training workspace

Review examples opens to compact rows showing the case reference, date added, capture reason, outcome and review status. Open one row at a time to edit its review and disclose the original evidence. Bulk selection and run actions sit above the rows. Case search holds live retrieval controls and held-out comparisons. Run history shows completed offline training and evaluation runs.

## Date filter and selection

Confirmed controls include date filtering, individual multi-select and Select all. Proposed behavior for the [training screen](../../wireframes/admin-dataset.svg) follows.

- Filter by date added to the dataset. From and To include both dates in the displayed local calendar. Either bound can be empty. Reject reversed dates. Clearing both bounds shows all authorized examples.
- Opening an example allows review and explicit approval or exclusion. Approval alone selects nothing. Only authorized examples approved for the selected task are eligible. Decision examples require a human decision. Training excludes held-out cases. Leave pending, unreviewed and excluded rows visible without selectable controls.
- Check or uncheck individual rows across pages. Show a persistent selected count and Clear selection. Select all names the eligible count and explicitly spans every matching page, or all eligible cases when unfiltered. Capture those IDs at that moment. Later additions and approvals stay unchecked. Unchecking a selected row removes it until explicitly selected again.
- Keep selection across page changes. Before applying or clearing changed filters with a selection, offer “Clear selection and apply” or “Cancel”. Cancel retains both the prior filters and selection. Never carry hidden selections into a different filter.
- Let reviewers inspect selected IDs across pages. Before starting, recheck authorization, filter and eligibility. If the set changed, stop and show affected records for reconfirmation. Disable training at zero. Only explicit Start training uses the displayed selection. Clearing, declining and evaluation alone cannot start training.

## Acceptance examples and verification plan

1. Contest a quote recommendation and ultimately quote. Verify the challenge and final agreement are both retained. An unchallenged quote agreement stays out.
2. Override quote with referral. Require the [underwriter’s own comment](../decision-panel/README.md) about verification and justification. Compare the audit text verbatim after extracting the AI summary.
3. With an explicit abstention, confirm no example qualifies on that basis before a human decision. After decision, preserve abstention without substituting a recommendation.
4. Select A, exclude B and leave C unreviewed. Decline training and verify no run. Explicitly start a separate run with A selected and verify only A is included. Confirm active model, thresholds and deployment remain unchanged.
5. Verify an unauthorized user cannot inspect examples or initiate training. Confirm exclusion never deletes audit evidence.

6. For February 1–28, select TF-1038 and TF-1039. Confirm two selected. Select all 12 eligible matches across three pages. Uncheck one and verify 11 remain. Excluded TF-1040, pending TF-1041 and unreviewed TF-1043 stay out.
7. Cancel a date change and retain 11. Confirm clearing dates and verify zero selected. Select all unfiltered and verify only authorized approved records with decisions qualify. Clear selection and verify Start training is disabled.
8. Check both boundary dates and reject a reversed range. After bulk selection, add a newly approved case and revoke approval on one selected case. Verify the new case stays out and the run stops for review.

9. Within the five displayed February rows, Claims history matches TF-1038 and TF-1040. Only TF-1038 is eligible. With From set to February 4, only excluded TF-1040 matches those five. Verify all matching pages obey both filters.
10. Filter No recommendation to find TF-1039. Change its Valuation category to Occupancy. Verify the automatic reason, human referral and approval persist and no training starts. Verify TF-1040 retains Contested without Override after the quote is upheld.

## System impact and open questions

See the [system diagram](../../system.excalidraw). How should staff record a challenge that ends in agreement? Which permission grants and retention periods should apply?

## Version 0 status

Admin approval, label filtering and rechecking eligibility before training passed database tests. The first version displays all matching rows together. See the [backend verification report](../version-zero/README.md).
