# Staff case queue

**Status** — Routing and visibility agreed. Frontend template prepared. Backend connection pending.
**Source** — Project owner requested Assigned to me and All tabs for underwriting staff.
**PRD** — [Case analytics](../../PRD.md#case-analytics)

## User need

Underwriting staff need to find their own cases quickly and switch to a wider queue when needed.

## Scope

Add Assigned to me and All to the staff case list. Preserve stage filtering and newest-first sorting within the chosen tab.

## Behavior

- Assigned to me uses the signed-in account identifier and the recorded owner for that role. Use the existing underwriter owner for regular underwriters and a separate assistant owner for assistant review.
- All shows the flagged queue for assistants and a limited team-wide list for regular underwriters. The proposed fields are case reference, stage, and assignee display names. Omit drafts and send only these fields for cases the viewer cannot open.
- Assign newly flagged cases round-robin among active assistants. Keep the same assignment when broker replies on the same case. Proposed fallback when nobody is active is to leave the case unassigned and visible in the shared queue.
- Keep the assigned underwriter and any future assistant assignment distinct. Underwriter assignment continues to govern human decision authority.

## Acceptance criteria

- Given two cases assigned to different assistants and one unassigned flagged case, each assistant sees only their own case under Assigned to me. All includes all three when they are in that assistant’s scope.
- Given a case assigned to another underwriter, Assigned to me excludes it. All shows its limited row. A direct URL to the full case still respects existing authorization.
- Given a selected stage, switching tabs retains that stage filter and refreshes the visible case list.

## System impact

[Case visibility](../../server/records.py) defines the authorized set. [Workspace rendering](../../server/views.py) and [analytics](../../server/analytics.py) consume it. A personal assistant assignment requires persistent ownership separate from the existing underwriter owner. See the [system diagram](../../system.excalidraw).

## Verification

The template tests verify selected tabs, retained stage filters, empty cases, and non-clickable limited rows. `./run-local.sh test` passed 85 tests and mypy. Once the backend is connected, test distinct staff accounts, round-robin ownership and direct-link access, then verify both tabs in the browser.

## Backend connection

- In [schema.sql](../../server/schema.sql), add a nullable assistant owner alongside the current underwriter owner. Existing cases can keep a null assistant owner until a backfill policy is agreed.
- In [roles.py](../../server/roles.py), add assistant selection using an atomic rotation counter separate from the underwriter counter. In [cases.py](../../server/cases.py) and any [clarification reassessment](../../server/clarify.py) where work newly needs an assistant, assign only if there is no recorded assistant. Persist assignment and its audit event in the same transaction. If assigned, send the in-app notification to that assistant.
- In [views.py](../../server/views.py) and [analytics.py](../../server/analytics.py), validate tab and stage and supply a `staff_queue` view model to the analytics page for assistants and regular underwriters. Default the tab to `mine`. Include `tab` (`mine` or `all`), `stage` (filter key or empty), `stage_label`, and `rows`. Each row contains only `id`, `stage`, `underwriter`, `assistant`, and `can_open`. Derive `can_open` from existing case visibility. Query only the needed metadata for team rows. Review whether a staff team boundary must be introduced before broadening list visibility beyond the single-organization demo.
- Keep the existing detail, evidence, and mutation authorization in place. Never use the team list query as the source for those checks.

## Open questions and decisions

- Confirm metadata fields, treatment of existing flagged cases, and handling when an assigned assistant becomes inactive.
