# Auditor case review

[Project owner decision](../../PRD.md#auditor-case-review) · Auditor is the fifth portal role. Scoped read-only permissions are proposed. The [append-only audit log](../audit/README.md) is required for all five roles.

**Escalation view.** Within the authorized timeline, display each [review event](../audit/README.md#escalation-history) separately with its own evidence and reasoning. Verify the auditor can distinguish the original referral, current authorized decision and any later broker release.

## User need

Reconstruct what staff knew at each decision, why they acted and what the broker received.

## Proposed scope and behavior

A [System Admin](../access/README.md) grants read-only access within an assigned audit scope. Apply scope to lists, direct links, historical versions and supporting evidence. Auditors cannot edit cases, make underwriting decisions, send outcomes or change permissions.

For each authorized case, show the evidence available at decision time, warnings and assistant findings, the original model recommendation and reasons or explicit abstention, reviewer, time, decision, rationale and verbatim override comment. Preserve prior referrals. Distinguish an unsent decision from the [broker release](../broker-outcome/README.md), including the sender, time and reviewed message when sent.

Use one [case timeline](../clarification/README.md) for all rounds. Review original submission evidence, each request, reply, revised evidence, reassessment, decision and release together without switching cases.

## Acceptance examples and verification plan

1. Grant case A only. Verify B and its evidence are unavailable even by direct link. Revoke A and verify access ends.
2. Review a referral followed by corrected evidence and a senior decision. Show the original evidence for the first decision and the correction for the second. Check the correction links to the original and identifies actor, time and reason.
3. Compare an override with an abstention. Verify the original advice and comment remain intact for the override and no advice is invented for the abstention.
4. Before Send, show the decision without a release event. After Send, show a distinct release event.
5. Deny case edits, decisions, broker sends and access changes. Verify that neither Auditor nor System Admin can edit or delete an audit event.

## System impact and open questions

See the [system diagram](../../system.excalidraw) and [workflow](../../workflow.excalidraw). How should administrators define scope? Should export be available, and under what restrictions?

## Version 0 status

The test auditor retrieved the original workbook and read release history. The local scope is all submitted cases in one insurer. Export and narrower scoping remain open. See the [backend verification report](../version-zero/README.md).
