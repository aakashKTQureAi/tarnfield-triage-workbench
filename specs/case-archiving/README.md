# Archive cases after an unanswered request

**Status** — Owner-confirmed archive option and configurable waiting period. Backend and portal controls are pending.

**PRD** — [Case archiving](../../PRD.md#case-archiving)

## User need

Brokers and underwriting staff can clear stalled cases from active work while keeping the original record for reference.

## Behavior

- Let a broker archive their own eligible case. Let authorized underwriting assistants and underwriters archive eligible cases they can access. Archive is an explicit action after the inactivity window is met. The server rechecks eligibility when the action is submitted.
- Default to **7 days**. The System Admin can change the portal-wide default. The broker, underwriting assistant or underwriter can set a case-specific period within their authorized scope. Proposed precedence is case override, then admin default, then the built-in seven days. The portal shows the effective period and which setting supplied it.
- Proposed start of inactivity is the time an open request last asked the other party for a response. A reply pauses eligibility while it is reviewed. If more information is requested, start a new waiting window. A case with no outstanding response does not qualify on age alone.
- Mark an archived case as archived and remove it from active lists. Retain the original case ID, decision, documents, assignment and audit history. Stop its pending reminder notifications. Record who archived it and when. A restore action and how it restarts the wait are proposed for a later decision.

## Portal design

In the case header, show the waiting party and the date the case becomes eligible. Present **Archive case** as a secondary action once eligible. In case settings, show the period and allow **Use admin default**. Add **Default archive period** under System Admin settings and an Archived view for authorized users. Existing broker privacy and staff authorization continue to apply.

## Acceptance and verification

- With an unanswered request and the default setting, reject archive just before seven days and allow it at seven days. Never archive automatically.
- Change the admin default to ten days and configure a five-day override on one case. Verify the case uses five days and another case uses ten.
- Verify an authorized broker, assistant and underwriter can archive an eligible case, and a broker or staff member outside case scope cannot. Test a simultaneous reply and archive against the same case version.
- Verify archived evidence remains retrievable by authorized users, the case disappears from active views, and any queued reminders are skipped.

## Backend handoff

Persist the portal default separately from the case override. Derive eligibility from durable clarification request and response timestamps, using the same source as [broker reminders](../broker-reminders/README.md). Expose effective days, waiting party and archive eligibility to the frontend. Add the authorized archive action and settings changes to the existing case dispatcher. Recheck eligibility and suppress related reminder jobs in the same transaction. Use the existing audit snapshot and case version checks.

## Open decisions

Confirm acceptable minimum and maximum periods, whether changing the admin default applies to requests already open, and the restore policy.
