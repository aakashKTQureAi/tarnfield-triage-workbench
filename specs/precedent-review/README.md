# Similar-case advisory review

**Status** — Owner approved and implemented locally.
**PRD** — [Similar-case advisory review](../../PRD.md#similar-case-advisory-review)

## Scope

After the first assessment, use approved prior decisions to challenge the advisory recommendation. Only the authorized underwriter can record a decision. Staff approvals and audit history remain separate from model training.

## Behavior

- [Postgres retrieval](../../server/precedents.py) extracts up to 20 distinct English keywords from current business operations, filters by the same coverage type, and ranks eligible matches with indexed full-text search. Return at most five, with deterministic tie-breaking and at most one result per prior case. No matching examples means no second model call.
- Search approved historical imports with a known coverage type and approved examples tied to the latest decision of a released case. Exclude the current case, earlier decision versions, pending or excluded examples, and evaluation holdouts. Newly released decisions enter the review dataset as unreviewed if their latest review has no example yet.
- [The comparison](../../server/precedent_review.py) passes prior outcomes and keywords already present in the current submission. The provider gets no historic documents, names, case IDs or free-text reasons. Treat prior decisions as context and require any revised advisory to be grounded in current evidence.
- Preserve the initial and revised advice and the selected example IDs in the case and its append-only audit snapshot. Display the revised advisory and put the initial advisory and match count in Assessment details. Keep scores, mandatory referrals and the review ownership rules independent. Skip comparison for unresolved flags, unavailable fit, or a mandatory referral at the current tier. An unavailable provider preserves the baseline.
- Reviewers may approve examples through Training examples. Imported historical records need a coverage type for case matching. The indexed keyword ranking is the first local approach. Evaluation of effectiveness on insurer-held cases is pending.

[Hybrid search](../hybrid-case-search/README.md) shares candidate eligibility with keyword search. When enabled and ready, live retrieval merges the rankings and the model screens the top five for relevance. The offline tool evaluates the same retrieval strategy separately.

## Verification

Use a clean synthetic submission to exercise assessment → SQL retrieval → revised advisory → pending human decision. Verify the five-case limit, coverage and approval filtering, privacy of original records, and retention of first-pass advice. Use the [editable system diagram](../../system.excalidraw) for the review flow.
