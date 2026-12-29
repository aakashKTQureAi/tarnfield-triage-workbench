# Property underwriting guide for the demo

**Draft for review** · [PRD](../../PRD.md#property-guide-for-the-demo) · Property only. Dana confirmed the authority limits and referral rule in [discovery Q4](../../PRD.md#client-discovery). The property examples and recommendation logic below are proposals.

## User need

Underwriters need to distinguish an evidence gap, a guide exception and a limit on who may quote.

## Proposed priority

1. **Surface documented exceptions immediately.** Cite the applicable guide entry and evidence. Recommend mandatory referral even if the risk is within the reviewer’s quote limit. Preserve any concurrent [assistant flags](../assistant-flags/README.md). If applicability is uncertain, ask the assistant to verify it.
2. **Resolve material gaps before relying on affected facts.** For a prior fire without repair or remediation evidence, cite the loss record and have the assistant ask what was repaired, when and what evidence supports it. Keep the [clarification](../clarification/README.md) on the existing case. After submission, route unclear building details or newly uncertain values to the assistant for source verification. Preserve the [draft conflict block](../building-value-conflicts/README.md). Never infer a confirmed total from disputed values.
3. **Apply authority to confirmed total insured value (TIV).** Use the tiers below. Escalation for authority alone does not imply poor guideline fit.
4. **Offer advice for human review.** With sufficient evidence of fit, no mandatory exception and a reviewer within authority, the model may recommend quoting with cited reasons. Keep fit unavailable when assessment is impossible. Only an authorized underwriter can [quote, decline or refer](../decision-panel/README.md).

## Confirmed authority and boundary checks

| Confirmed TIV | Required authority | Synthetic checks |
| --- | --- | --- |
| Up to and including $10M | Standard underwriter may quote | $10,000,000 |
| Above $10M through $50M inclusive | Senior underwriter may quote | $10,000,001 and $50,000,000 |
| Above $50M | Chief Underwriting Officer review | $50,000,001 |

## Acceptance examples and verification plan

- At $8M with a documented exception and missing fire repair evidence, keep mandatory referral visible alongside the assistant request. Neither the fire nor the missing evidence automatically declines the case.
- If a revised schedule puts a previously confirmed $9M total in doubt, preserve both versions. Verify the discrepancy before relying on a tier. If the broker confirms $12M, require senior authority.
- For each boundary above, assume documented fit and no exception. Check the reviewer level, then repeat with a guide exception and verify mandatory referral takes precedence. Confirm no recommendation finalizes the case.

## Scope and open questions

Use the existing [workflow](../../workflow.excalidraw). Which property examples should illustrate fit, and what would resolve the repair question? This draft defines no hard exclusions, pricing rules or general liability criteria.

## Version 0 status

Illustrative local checks recognize explicit guide exceptions and prior fire patterns. Authority limits have boundary tests. The insurer guide is unavailable. See the [backend verification report](../version-zero/README.md).
