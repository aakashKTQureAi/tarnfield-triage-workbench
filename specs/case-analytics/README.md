# Case analytics dashboard

**Status** — Owner-confirmed analytics for underwriting assistants and underwriters. System Admin also has a portal-wide view. The local frontend preview uses labeled sample data. Live aggregation is pending.

**PRD** — [Case analytics](../../PRD.md#case-analytics)

## User need

Staff can see case volume, review bottlenecks, assignments, archive counts and distinct brokers who submitted cases.

## Behavior

- Show total submissions, active cases, archived cases and distinct submitting brokers. Exclude drafts. Count distinct broker accounts from cases in scope.
- Break submissions down by Waiting for broker, Under review, Awaiting release, Released and Archived. Active totals include waiting, review and awaiting release. Archive status takes precedence so each case contributes to one stage only.
- Make every stage bar and the Submissions, Active cases and Archived cards open a matching case list. Show submission name, stage and assignee, with an empty state for a zero count. Allow clearing the filter.
- Show a table grouped by assigned underwriter and stage. Keep original ownership through assistant review and escalation. Include an Unassigned row if a submitted case has no recorded owner.
- Admin sees the portal-wide aggregate. Assistants and underwriters, including senior and CUO reviewers, see counts only for cases within their authorized read scope. Broker and Auditor do not see the dashboard. Use display names for staff and avoid listing broker contact information.

## Backend handoff

Use the same case visibility policy as [records.py](../../server/records.py) for underwriting roles. Assemble a typed summary server-side for the analytics query in [views.py](../../server/views.py) and [admin.py](../../server/admin.py), after authentication and role checks. Provide the `analytics_summary` context to [analytics.html](../../server/templates/analytics.html). It takes:

- `submitted`, `active`, `archived`, and `brokers` as nonnegative integers.
- `stages` as an ordered list of `{key, label, count}` entries.
- `assignments` as a list of `{name, counts}` entries, with counts in the same order as stages.

When `case_filter` is present, validate it against `all`, `active` and the stage keys. Return `drilldown` as `{key, label, cases}` in the summary; each case has `name`, `stage` and `assignee`. Apply the same visibility and stage definitions to the counts and case list.

Map `Action needed` to Waiting for broker and distinguish unreleased decisions from released ones using the recorded send. Keep [archived case](../case-archiving/README.md) counts unavailable until the field exists in live case state. Use an empty summary to report a genuine zero volume. An absent summary leaves the preview or unavailable state visible. Date and reviewer filters can be evaluated after the first live aggregation.

## Acceptance and verification

Local role tests passed for Admin, Assistant, Underwriter and Senior. Broker and Auditor query-string checks confirmed the dashboard is hidden. Chrome opened the preview for Admin and both underwriting roles and checked the 390 px layout. For production aggregation, verify distinct broker counts, no draft inclusion, reconciled stage totals, correct archive and release precedence, and denial of aggregate leakage across staff scopes.

The preview drill-down passed count and assignee tests. Chrome verified the Active cases card and Archived bar on a phone-width viewport. Live case lists await the same backend aggregation.
