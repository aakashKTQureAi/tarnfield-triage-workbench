# Policy system handoff

[Approved POC trigger](../../PRD.md#policy-system-handoff) · [Client discovery Q5](../../PRD.md#client-discovery) confirms create and read operations. The client has not specified the field mapping or duplicate prevention capabilities.

## User need

An underwriter should release a reviewed outcome once. A policy outage must not delay broker access, lose the decision or require staff to repeat Send.

## Agreed behavior and storage

- Only an authorized underwriter’s explicit [Send](../broker-outcome/README.md) for a final quote or decline starts the handoff. No handoff for a draft, saved decision, referral or clarification.
- Persist one pending work item per released outcome in the workbench database. Keep it across restarts until policy creation is confirmed. Release the broker message independently of the remote API.
- Create one policy-system record per final outcome. A repeated attempt uses the same outcome identity. Never rerun the broker release or advance assignment.
- Retain the permanent case and [append-only audit history](../audit/README.md) separately from temporary delivery state.

## Proposed integration design

Commit the portal release and pending item together locally. Use a stable outcome reference, a snapshot of the released decision and delivery status. Proposed business fields are case reference, quote or decline, rationale and applicable terms. For quotes these include coverage, premium, limits, applicable deductible and conditions. Keep the internal payload distinct from the broker message.

If creation definitely failed, retry the pending operation. If the response was lost, creation may already have succeeded. Reuse the same idempotency key if supported. Otherwise read and match the existing record using a known external ID or a supported reference lookup. Confirm a match without another create. If neither safe retry nor reliable lookup is available, retain the item for manual reconciliation. Do not assume the read API supports searching by case reference or treat a timeout as proof of failure.

Mark confirmed only on reliable evidence of creation. Append confirmation and the external reference to the case history. Any later cleanup applies only to confirmed delivery work items.

## Acceptance examples and verification plan

Use a stand-in API and synthetic outcomes.

| Scenario | Expected result |
| --- | --- |
| Save quote or decline without Send | Generic Decision made status, no released message or handoff |
| Refer, then escalate | Under review, no handoff until a later final quote or decline is sent |
| Send a quote during outage, then restart | One visible broker release and one durable pending item. Recovery creates one policy record and never resends to the broker. |
| Send decline, create succeeds but response is lost | Reconcile the existing record or safely retry using the same key. One decline record and no duplicate release. |
| Unknown result with no reliable lookup or deduplication | Keep pending for reconciliation. No blind create. |
| Repeat processing after confirmation | No second record or message. Case and audit events remain available after work item cleanup. |

## Open questions

Which fields and identifiers does the API accept? Does it support idempotent creation or reference lookup? What retry schedule, manual reconciliation ownership and cleanup policy should apply?

## Version 0 status

A transaction persists the handoff at Send. The retry test simulated a timeout and confirmed recovery. A separate provider mock verified read-before-create. Real contract confirmation is pending. See the [backend verification report](../version-zero/README.md).
