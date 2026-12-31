# Staff case queue

**Status** — Tabs requested. Assignment and visibility details pending.
**Source** — Project owner requested Assigned to me and All tabs for underwriting staff.
**PRD** — [Case analytics](../../PRD.md#case-analytics)

## User need

Underwriting staff need to find their own cases quickly and switch to a wider queue when needed.

## Scope

Add Assigned to me and All to the staff case list. Preserve stage filtering and newest-first sorting within the chosen tab.

## Behavior

- Assigned to me uses the signed-in account identifier and the recorded owner for that role. Regular underwriters already have a recorded owner. Assistants currently share flagged cases and need a personal assignment before this tab can show their cases.
- All shows cases the signed-in user is authorized to see. A wider underwriter queue would require an explicit visibility decision and server-side access checks.
- Keep the assigned underwriter and any future assistant assignment distinct. Underwriter assignment continues to govern human decision authority.

## Acceptance criteria

- Given two cases assigned to different assistants and one unassigned flagged case, each assistant sees only their own case under Assigned to me. All includes all three when they are in that assistant’s scope.
- Given a case assigned to another underwriter, Assigned to me excludes it. All follows the approved visibility rules, including when a user opens a case by direct URL.
- Given a selected stage, switching tabs retains that stage filter and refreshes the visible case list.

## System impact

[Case visibility](../../server/records.py) defines the authorized set. [Workspace rendering](../../server/views.py) and [analytics](../../server/analytics.py) consume it. A personal assistant assignment requires persistent ownership separate from the existing underwriter owner. See the [system diagram](../../system.excalidraw).

## Verification

Pending implementation. Test distinct staff accounts, unassigned cases, tab and stage combinations, and direct-link access. Verify each tab with two separate staff sessions in the browser.

## Open questions and decisions

- Decide whether assistants claim a flagged case or receive a round-robin assignment.
- Decide whether All for a regular underwriter stays within the existing scope or includes a limited team-wide list.
