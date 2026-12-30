# Case analytics dashboard

**Status** — Owner-confirmed analytics for underwriting assistants and underwriters. System Admin also has a portal-wide view. Implemented with persisted case records in the local portal.

**PRD** — [Case analytics](../../PRD.md#case-analytics)

## User need

Staff can see case volume, review bottlenecks, assignments, archive counts and distinct brokers who submitted cases.

## Behavior

- Show total submissions, active cases, archived cases and distinct submitting brokers. Exclude drafts. Count distinct broker accounts from cases in scope.
- Break submissions down by Waiting for broker, Under review, Awaiting release, Released and Archived. Active totals include waiting, review and awaiting release. Archive status takes precedence so each case contributes to one stage only.
- Make every stage bar and the Submissions, Active cases and Archived cards open a matching case list. Show submission name, stage and assignee, with an empty state for a zero count. Allow clearing the filter.
- Show a table grouped by assigned underwriter and stage. Keep original ownership through assistant review and escalation. Include an Unassigned row if a submitted case has no recorded owner.
- Admin sees the portal-wide aggregate. Assistants and underwriters, including senior and CUO reviewers, see counts only for cases within their authorized read scope. Broker and Auditor do not see the dashboard. Use display names for staff and avoid listing broker contact information.

## Backend implementation

The dashboard reuses the case visibility policy in [records.py](../../server/records.py) for underwriting roles. [views.py](../../server/views.py) and [admin.py](../../server/admin.py) pass scoped database rows to [analytics.py](../../server/analytics.py). The resulting `analytics_summary` context contains:

- `submitted`, `active`, `archived`, and `brokers` as nonnegative integers.
- `stages` as an ordered list of `{key, label, count}` entries.
- `assignments` as a list of `{name, counts}` entries, with counts in the same order as stages.

A recognized `case_filter` returns a drill-down for all, active or one stage. Each row shares the same stage and access scope as the count and shows a case name, short reference and assignee. An unknown filter leaves totals visible without opening a drill-down.

Action needed maps to Waiting for broker. The recorded send distinguishes released outcomes from decisions awaiting release. Only records with the stored Archived stage count as archived. The [archive action](../case-archiving/README.md) remains pending. A scope with zero submissions displays zero.

## Acceptance and verification

Database tests cover drafts, unique broker counts, stage and archive precedence, assignment, empty scopes and invalid filters. Authorized staff see their own case scope and admin sees the portal-wide count. Broker and Auditor access is denied. Chrome verified the live Active cases and Archived drill-downs at 390 px.
