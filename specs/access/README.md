# Portal roles and access

[Approved POC design](../../PRD.md#portal-roles-and-access) · Five roles. Verified brokers receive immediate access. System Admins control staff access.

## Case labels

Authorized assistants and standard, senior and CUO underwriters can create and apply multiple [reusable case labels](../case-labels/README.md). Check case scope on the server. Adding metadata never grants editing access to a review row or permission to train.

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

## Shared case record

Check case access, role, record owner, fields and draft state on the server for every read and write. Show authorized cross-role records as read-only, without edit or delete controls. Hide unauthorized content. Reject direct requests and mixed updates that attempt to overwrite or remove protected fields, including through replacement of the case.

- Assistants may revise their own open findings and clarification drafts. Underwriter decisions, terms, rationale and release records are read-only to them.
- Underwriters may revise their own open decision, terms, rationale and broker message drafts within authority. Assistant findings and clarification records are read-only at standard, senior and CUO levels.
- Ownership grants no right to rewrite or delete finalized records, sent messages, original evidence or audit events. Preserve evidence versions and append attributed events to the same case history.

**Proposed disagreement workflow.** Add a separately attributed note or return the issue to its owner. A correction to finalized work appends a linked event with actor, time and reason, preserving the original.

**Same-role protection.** Enforce reviewer identity as well as role and authority on the server. A reviewer may write only their own authorized open draft. Even a senior or CUO cannot edit, delete, attach documents or append notes to someone else’s row. Disable those controls and reject direct requests. Verify a senior can instead add a separate review to the same case. A returning reviewer also starts a fresh entry after recording a review.

## Dataset permissions

An authorized System Admin or explicitly permitted stakeholder can review the [curated dataset](../review-dataset/README.md), select or exclude individual examples and explicitly start or decline training. This is a permission within the existing role model. It conveys no underwriting authority. Brokers and staff without authorization cannot access the dataset or start a run.

## Acceptance examples and verification plan

- On a shared authorized case, save an assistant’s own draft question and an underwriter’s own draft terms. Verify each succeeds independently and records its actor. Confirm out-of-scope content stays hidden.
- As assistant, attempt to update and delete underwriter rationale, terms and release data. Repeat as standard, senior and CUO underwriters against assistant findings and clarification. In both directions verify read-only controls and server denial of direct and mixed writes, with no partial change.
- After finalization, retry each owner’s draft edits and deletes. Expect denial. Verify a new evidence version preserves the original and appends to the same timeline.
- Attempt to edit and delete an existing audit event under each of the five roles. All attempts must fail without changing the original, including after an administrative permission change.
- Under the proposed Auditor permissions, verify access to an assigned case and denial for an unassigned case.
- Use two broker profiles. Verify each can open only its own cases, including through direct links. Neither sees staff notes, scores or recommendations.
- Have an assistant verify a flag and request evidence. Verify the assistant cannot finalize the underwriting decision.
- Escalate a $12M risk to senior authority and a $51M risk to CUO authority within the same Underwriter role. Check both [model signals](../review-routing/README.md) remain visible through authorized escalation.
- Have a System Admin create a staff account, approve a pending staff account and change a role permission. Verify the affected permission changes without granting the administrator underwriting authority. Attempt all three decision actions with admin access alone and expect denial.
- Complete [both verifications](../broker-authentication/README.md) with no admin action. Confirm immediate access to the broker’s own drafts. Attempt to grant each staff role from the broker account and verify that all attempts fail and the role stays Broker.

## System impact and open questions

See the [system diagram](../../system.excalidraw). Who can grant underwriting authority levels? Which authorizations govern [optional insurer data setup](../insurer-onboarding/README.md)?

Staff join via a [work email invitation](../staff-invitations/README.md). The prototype keeps approval separate from signup.

## Version 0 status

Server sessions, staff approval, cross-role write restrictions and blocked prior-reviewer release passed integration checks. Admin assigns one role per account. Auditor scope is the single demo insurer. See the [backend verification report](../version-zero/README.md).

## Staff access controls · 31 December 2026

**Status** — Implemented and verified locally at the owner’s request after the reviewer portal hid revocation controls. Hosted deployment remains unverified.

In standard mode distinguish invited, inactive, active and current-user accounts. Separate role changes from access changes. Confirm the named person and impact before revocation and show when a role update will end sessions. Prevent unchanged role saves in the UI. Keep original server-side staff checks, audit events and session invalidation. Do not manage broker accounts from this list.

In the reviewer workspace explain fixed roles, allow role switching and provide an explicitly labeled page-only practice example. No server request may change shared roles. Test both modes in isolated Chrome profiles, including cancel, revoke, blocked login, restoration and role changes.

**Verification** — Run `UV_NATIVE_TLS=true ./run-local.sh test` with a disposable test database. All 111 tests passed and type checks passed across 57 files. In local Chrome, sign in as Admin, open Staff access, cancel a revocation, then confirm it for a synthetic Auditor with an active session. The session ended, login was blocked, Grant access restored login, and switching to Assistant and back worked. Unchanged role saves were disabled. In reviewer mode practice revocation and restoration on Robin Patel, then reload to see the initial state. Both layouts fit a 390-pixel viewport. No shared account changed. The unchanged-save guard applies to the UI. Direct requests retain existing server behavior.
