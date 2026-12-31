# Appetite and human decision

Proposed · [Client brief and discovery](../../PRD.md#client-discovery) · Q1 and Q4, December 28, 2026

## User need

Underwriters need to see appetite issues early and know who has authority to quote.

## Scope and proposed behavior

[Round-robin assignment](../assignment/README.md) sets the initial owner only. Apply quote limits and referral rules regardless of who received the case.

Uncertain guide applicability triggers [assistant review](../assistant-flags/README.md). A confirmed guide exception still requires human referral. Every [proposed route](../review-routing/README.md) reaches human underwriting. Neither evidence confidence nor guideline fit can override the guide or authorize a decision.

Review all [outstanding warnings](../broker-template/README.md) visible to the assigned underwriter from submission. Warnings alone do not determine the outcome.

Compare industry, building type and state against a quarterly guide. In the [decision panel](../decision-panel/README.md), explain the model’s advisory recommendation and show the applicable authority tier separately from the human decision. An authorized human underwriter selects quote, decline or refer. Senior and CUO are [authority levels within the Underwriter role](../access/README.md). System Admin access alone cannot authorize these actions. Use the latest [admin-published insurer guide](../underwriting-guide/README.md) for AI verification and use the built-in demo guide when no custom rules are set.

**Agreed escalation behavior.** Each referral keeps its originating review intact on the original case. The recipient adds a [separate review](../decision-panel/README.md#escalation-reviews) with their own rationale and evidence. During escalation show the pending destination and Under review. A referral alone never becomes a final outcome. Check that a further referral to CUO preserves both earlier reviews and that only an authorized final quote or decline can replace pending status.

## Acceptance criteria

- At every referral, both signals remain visible together to authorized higher-level reviewers, the assigned underwriter and underwriting assistants. A missing fit is shown as unavailable.
- Given a guide exception, indicate mandatory referral even below $10M. A person must record the referral.
- For an otherwise eligible risk, show underwriter authority through $10M total insured value, senior authority above $10M through $50M and Chief Underwriting Officer review above $50M.
- A recommendation can be available while the human decision remains pending. It never authorizes an outcome.

## Verification plan

Check each limit at equality and one dollar above. Repeat with a guide exception and verify that no recommendation finalizes itself.

## System impact and open questions

See the [system diagram](../../system.excalidraw). Review the [proposed property guide](../property-guide/README.md) for evidence gaps and authority checks. General liability criteria remain open.

## Version 0 status

Boundary cases at $10M and $50M and above each ceiling passed. Higher-tier reviews append a separate row. See the [backend verification report](../version-zero/README.md).
