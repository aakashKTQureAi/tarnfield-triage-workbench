# Decision evidence and policy handoff

Proposed · [Client brief and discovery](../../PRD.md#client-discovery) · Q5, December 28, 2026

## User need

Reviewers need to reconstruct what was known and why a person made a decision.

## Scope and proposed behavior

Keep the information used, agent recommendation, human decision, decision-maker and rationale together for each submission. The existing policy system uses free-text notes and supports create and read operations. Any demo handoff contract is provisional.

For [scoring feedback](../scoring-feedback/README.md), distinguish the initial evidence confidence and guideline fit (including unavailable fit), any assistant correction and the underwriter’s decision and rationale. Preserve their order and authorship.

## Acceptance criteria

- Given a sampled submission, a reviewer can reconstruct the information used, recommendation, person, outcome and reason.
- When a person chooses a different outcome, retain the original recommendation alongside the human decision and rationale.

## Verification plan

Walk through matching and differing decisions. Inspect each record independently. If a handoff is demonstrated, read the created record back from a stand-in. No implementation has been tested.

## System impact and open questions

See the [system diagram](../../system.excalidraw). Which fields should cross the API, and when? Are extra override controls needed? No retention period was specified.
