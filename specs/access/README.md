# Portal roles and access

[Approved POC design](../../PRD.md#portal-roles-and-access) · Five roles. Verified brokers receive immediate access. System Admins control staff access.

## User need

Brokers need private access to their own cases. Insurer staff need the permissions for their work while preserving responsibility for underwriting decisions.

## Agreed scope

| Role | Permitted work | Boundary |
| --- | --- | --- |
| Broker | General user who drafts, submits, tracks and replies on their own cases | No other broker’s files or internal underwriting information |
| Underwriting Assistant | Review [exceptions](../assistant-flags/README.md), verify evidence and request [clarification](../notifications/README.md) | Cannot finalize a quote, decline or referral as an assistant |
| Underwriter | Review assigned or authorized escalated cases and make human decisions | Apply the guide, mandatory referrals and [authority limits](../triage/README.md) |
| System Admin | Administer the portal across accounts, create and approve accounts, manage role permissions and authorizations | Administrative scope alone cannot authorize a quote, decline or referral |
| [Auditor](../auditor/README.md) | Proposed read-only review of assigned case histories | No edits, decisions, broker sends or access changes |

Under the proposal, System Admins grant audit scope. The scoping mechanism and export policy remain open.

**Confirmed audit restriction.** No role can edit or delete [audit events](../audit/README.md), including System Admin. Administrative permissions cannot grant an exception. Only authorized system processes append events.

Self-registration grants only the Broker role, immediately after both email and mobile verification succeed. Neither contact alone suffices. No admin approval applies to brokers. A broker cannot elevate their own permissions or create staff accounts.

The Underwriter role includes standard, senior and Chief Underwriting Officer (CUO) authority levels. Standard quote authority extends through $10M total insured value, senior through $50M. Above $50M requires CUO review. A guide exception still requires referral.

## Dataset permissions

An authorized System Admin or explicitly permitted stakeholder can review the [curated dataset](../review-dataset/README.md), select or exclude individual examples and explicitly start or decline training. This is a permission within the existing role model. It conveys no underwriting authority. Brokers and staff without authorization cannot access the dataset or start a run.

## Acceptance examples and verification plan

- Attempt to edit and delete an existing audit event under each of the five roles. All attempts must fail without changing the original, including after an administrative permission change.
- Under the proposed Auditor permissions, verify access to an assigned case and denial for an unassigned case.
- Use two broker profiles. Verify each can open only its own cases, including through direct links. Neither sees staff notes, scores or recommendations.
- Have an assistant verify a flag and request evidence. Verify the assistant cannot finalize the underwriting decision.
- Escalate a $12M risk to senior authority and a $51M risk to CUO authority within the same Underwriter role. Check both [model signals](../review-routing/README.md) remain visible through authorized escalation.
- Have a System Admin create a staff account, approve a pending staff account and change a role permission. Verify the affected permission changes without granting the administrator underwriting authority. Attempt all three decision actions with admin access alone and expect denial.
- Complete [both verifications](../broker-authentication/README.md) with no admin action. Confirm immediate access to the broker’s own drafts. Attempt to grant each staff role from the broker account and verify that all attempts fail and the role stays Broker.

## System impact and open questions

See the [system diagram](../../system.excalidraw). Who can grant underwriting authority levels? Which authorizations govern [optional insurer data setup](../insurer-onboarding/README.md)? No implementation has been tested.
