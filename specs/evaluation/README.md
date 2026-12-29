# POC evaluation with unseen cases

[Project owner decision](../../PRD.md#poc-evaluation) · Evaluators choose the cases and judge the results.

## User need

Evaluators need to see how the workbench handles unfamiliar commercial insurance submissions and judge its reasoning against the evidence they supplied.

## Scope and behavior

Evaluators create their own unseen synthetic property, general liability or combined submissions. They use the ordinary [broker portal](../broker-upload/README.md) and [supported template](../broker-template/README.md). Use the existing role permissions throughout review. No fixed case count, two-case script, preloaded scenario or hardcoded recommendation is required or used to determine results.

The same agents and rules process every supported case. Cite the submitted evidence for extracted facts, warnings and advice. Identify missing evidence and explain uncertainty. Do not invent facts to force a recommendation. Keep existing draft blockers in place. Submitted cases with missing or uncertain material evidence receive [human review](../assistant-flags/README.md). Preserve mandatory referrals and authority limits. Only an [authorized human underwriter](../decision-panel/README.md) can quote, decline or refer.

## Acceptance criteria

- A previously unseen supported submission can proceed without selecting a sample or uploading historical training data.
- Renaming a file or changing a case identifier alone cannot determine its recommendation. Changing material evidence must lead to reassessment based on the new facts.
- Evaluators reviewing an authorized staff view can trace findings to the supplied sources, distinguish unavailable fit from low fit and tell model advice apart from the human decision. Broker views remain private to the submitting broker.
- Missing required fields or unresolved building values prompt correction before submission. Missing claims history permits submission with a warning and triggers assistant review.

## Verification plan

Use internal synthetic fixtures for development and regression checks only. Vary document layouts, identifiers, coverage combinations and evidence quality. Compare outputs with the submitted facts and applicable guide. Check that unsupported conclusions are flagged and no case is finalized automatically. These checks do not prescribe evaluator inputs or expected dispositions.

## Boundaries

[Optional insurer evaluation](../insurer-onboarding/README.md) measures model performance on authorized historical data. POC evaluation exercises the live product workflow using synthetic cases and requires no training or model changes.

## Version 0 status

Four local examples generate files and call the regular intake path. Independent uploads use the same parser. The synthetic cases are voluntary. See the [backend verification report](../version-zero/README.md).
