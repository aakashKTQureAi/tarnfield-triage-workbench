# Staff case queue

**Status** — Implemented and verified locally. Hosted release pending.
**Source** — Project owner requested Assigned to me and All tabs for underwriting staff.
**PRD** — [Case analytics](../../PRD.md#case-analytics)

## User need

Underwriting staff need to find their own cases quickly and switch to a wider queue when needed.

## Scope

Add Assigned to me and All to the staff case list. Preserve stage filtering and newest-first sorting within the chosen tab.

## Behavior

- Assigned to me uses the signed-in account identifier and the recorded owner for that role. Use the existing underwriter owner for regular underwriters and a separate assistant owner for assistant review.
- All shows the flagged queue for assistants and a limited team-wide list for regular underwriters. The team list shows case reference, stage, and assignee display names. Cases the reviewer can open also show the business name. Omit drafts and send only these fields for cases the viewer cannot open.
- Assign newly flagged cases round-robin among active assistants. Keep the same assignment when broker replies on the same case. If nobody is active, the case stays unassigned and visible in the shared queue. Existing unassigned cases remain in All. A legacy case receives an assignment when a broker reply sends it back for assistant review.
- Keep the assigned underwriter and any future assistant assignment distinct. Underwriter assignment continues to govern human decision authority.

## Acceptance criteria

- Given two cases assigned to different assistants and one unassigned flagged case, each assistant sees only their own case under Assigned to me. All includes all three when they are in that assistant’s scope.
- Given a case assigned to another underwriter, Assigned to me excludes it. All shows its limited row. A direct URL to the full case still respects existing authorization.
- Given a selected stage, switching tabs retains that stage filter and refreshes the visible case list.

## System impact

[Case visibility](../../server/records.py) defines the authorized set. [Workspace rendering](../../server/views.py) and [analytics](../../server/analytics.py) consume it. A personal assistant assignment requires persistent ownership separate from the existing underwriter owner. See the [system diagram](../../system.excalidraw).

## Verification

`./run-local.sh test` passed 88 tests and mypy. Tests cover rotation, assignment persistence on broker reply, missing active assistants, audit ownership, empty queues, stage filtering, limited team rows, and denied direct access. Chrome verified both staff roles, stage persistence when switching tabs, and case links.

## Backend implementation

- [Schema](../../server/schema.sql) stores nullable assistant ownership alongside underwriter ownership. [Staff routing](../../server/roles.py) rotates active assistants using a dedicated atomic counter. [Intake](../../server/cases.py) and [clarification](../../server/clarify.py) assign flagged work and notify the assistant in the same transaction as the case and audit event.
- [Queue builder](../../server/staff_queue.py) selects and filters the rows. It uses a metadata-only query for the regular underwriter’s All view and derives detailed case links from existing visibility. The staff queue has its own stage filter. Existing analytics totals retain their original access scope.
- The team list uses the single-organization boundary of this release. Detailed case, attachment and action authorization continue through the existing case permissions.

## Open questions and decisions

- Existing assistant assignments persist if a staff account becomes inactive. Automatic reassignment remains open.
