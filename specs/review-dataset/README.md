# Curated review dataset

[Project owner decision](../../PRD.md#overrides-and-curated-examples) · Automatic collection, explicit training choice.

## User need

Authorized reviewers need examples of disputed advice and gaps in model coverage without treating every human outcome as a correct training label.

## Collection and provenance

Automatically capture a contested recommendation when challenged, including a final override or a challenge later withdrawn or upheld. Preserve a pending decision until the authorized underwriter acts. Separately capture a model abstention once a human underwriter makes the decision. An ordinary unchallenged agreement or a missing fit signal alone does not qualify.

Keep each example linked to its [audit record](../audit/README.md). Retain the original recommendation and reasons or explicit abstention, challenge history, evidence snapshot or stable references, human outcome, decision-maker and verbatim free-text rationale. Include source case, model version when available, event times, review status and who changed it. Keep AI-extracted feedback separate from the source. A pending record cannot train a candidate.

## Review and training

An [authorized admin or explicitly permitted stakeholder](../access/README.md) reviews individual examples. Keep unreviewed, selected and excluded examples distinct. Exclusion leaves audit history intact. Reviewers may decline training entirely. An explicit training action uses only the selected examples for that run. Record the selection and initiating reviewer. An empty selection cannot fall back to all cases.

Collection, extraction and selection cause no direct learning. No automatic training, threshold changes or deployment. Keep [evaluation without training](../insurer-onboarding/README.md) available. The training method remains open.

## Acceptance examples and verification plan

1. Contest a quote recommendation and ultimately quote. Verify the challenge and final agreement are both retained. An unchallenged quote agreement stays out.
2. Override quote with referral. Require the [underwriter’s own comment](../decision-panel/README.md) about verification and justification. Compare the audit text verbatim after extracting the AI summary.
3. With an explicit abstention, confirm no example qualifies on that basis before a human decision. After decision, preserve abstention without substituting a recommendation.
4. Select A, exclude B and leave C unreviewed. Decline training and verify no run. Explicitly start a separate run with A selected and verify only A is included. Confirm active model, thresholds and deployment remain unchanged.
5. Verify an unauthorized user cannot inspect examples or initiate training. Confirm exclusion never deletes audit evidence.

## System impact and open questions

See the [system diagram](../../system.excalidraw). How should staff record a challenge that ends in agreement? Which permission grants and retention periods should apply? No implementation has been tested.
