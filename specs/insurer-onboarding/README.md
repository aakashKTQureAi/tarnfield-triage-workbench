# Optional insurer data setup

[Project owner decision](../../PRD.md#optional-insurer-data-setup) · Optional access and explicit choices are agreed. The training method and validation design remain open.

This optional historical-data workflow is separate from [POC evaluation with unseen cases](../evaluation/README.md).

## User need

An insurer can begin with defaults immediately and later use historical examples to assess or improve [evidence confidence and guideline fit](../review-routing/README.md).

## Agreed behavior

- Skip setup without uploading history. Default scoring and case review remain available. Return later without disrupting existing cases.
- Restrict setup and results to authorized insurer staff using their own authorized data. Brokers cannot access this area. Pair original case documents with decisions and reasons.
- Upload only stages data. The insurer explicitly chooses **evaluation only** to test the current model without fitting parameters, or **training and evaluation** to fit a candidate and assess it. Neither choice changes the active model automatically.
- Threshold tuning adjusts routing cutoffs independently of model parameters. It is not training. Neither evaluation nor training automatically activates a candidate model or threshold.

For [curated case examples](../review-dataset/README.md), only individually selected examples may enter a training run. Review, selection and upload never initiate training. An authorized reviewer can decline training or explicitly start a candidate run. No automatic promotion or threshold update follows.

## Proposed data preparation

Use de-identified sample cases for the demo. Keep unmatched records out of evaluation until reconciled. Preserve corrections, their sources and the applicable guide version where available.

| Review question | Proposed evidence and label |
| --- | --- |
| Was the case ready at intake? | A reviewer compares original documents with documented corrections or later requests. Label ready, needs clarification or unknown. Missing correction history alone does not establish readiness. |
| How well did the risk fit the guide? | Evaluate the original evidence against the applicable guideline independently of the decision. Mark fit unavailable when evidence or the relevant rule is insufficient. |
| What did the person decide and why? | Retain quote, decline or referral and the rationale as context. Distinguish authority limits from guide exceptions. Never translate a disposition directly into either label. |

## Proposed validation and approval

1. Reserve held-out cases before fitting any candidate or selecting thresholds. Keep all versions of each case together. Score only information available at intake. Keep later corrections, decisions and reasons out of model inputs.
2. Establish separate baselines. For an explicitly requested training run, fit only on development cases. For evaluation alone, leave parameters untouched. Compare proposed cutoffs separately. Never average the signals.
3. Freeze the candidates and compare them on held-out cases. Report missed material gaps, disagreement with reviewed fit and assistant workload separately. Exclude unavailable fit from numeric comparisons and report its count.
4. Require a human to review results and approve any model or threshold change before adoption. Upload and evaluation do not retrain a model, change live routing or override [assistant flags](../assistant-flags/README.md), referral rules or human authority.

## Acceptance examples and verification plan

- Skip with no data and open a case using defaults. Return later and upload authorized examples. Verify upload alone starts no training and changes no active settings.
- Choose evaluation only. Verify results are available with the same model parameters and routing thresholds.
- Explicitly choose training and evaluation. Verify a candidate is evaluated separately and remains inactive. Compare different cutoffs on the same fixed model without refitting it.
- A complete $12M case referred solely because a standard underwriter lacks quote authority can be ready and fit the guide. Referral alone must not produce a negative fit label.
- A missing schedule supplied later can support a needs-clarification label at intake. A later quote cannot make the original evidence complete.
- Verify an unmatched decision stays out of evaluation and that no held-out case version appears in threshold selection.
- Check that a broker cannot access uploads or results. Confirm offline runs create no live case, assignment, alert or automatic activation.

## System impact and open questions

See [offline scoring evaluation](../scoring-feedback/README.md) and the [system diagram](../../system.excalidraw). Which training method should be supported? Which [role permissions](../access/README.md) authorize dataset access, training, evaluation and approval of changes? Which historical guide versions and corrections are available? What validation criteria would justify adoption?

## Version 0 status

The admin import test uploaded an authorized historical workbook and verified that the new example required explicit approval before selection. See the [backend verification report](../version-zero/README.md).
