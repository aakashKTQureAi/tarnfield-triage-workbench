# Broker clarification reminders

**Status** — Owner confirmed follow-ups for requests from underwriting assistants and underwriters. Daily cadence is the proposed default. Scheduling and delivery are pending.

**PRD** — [Broker clarification alerts](../../PRD.md#broker-notifications)

## User need

Keep outstanding requests visible to the broker so staff can get missing information without manually chasing replies.

## Behavior

- Start tracking when an authorized staff member sends a request on a submission. Send the initial alert through the existing case workflow. Use the same tracking and reminder rules for future agent-issued requests.
- Proposed cadence is one reminder after 24 hours without a reply, then daily while the broker owes a response. Group pending items into one reminder per case per interval. Include an authenticated portal link and keep evidence and internal underwriting details inside the portal.
- Pause reminders when a broker reply is awaiting review. Stop them once staff or the agent confirms the requested information is sufficient, or when the request is withdrawn or the case closes or is [archived](../case-archiving/README.md). If review identifies items still owed by the broker, resume reminders for those items. Linked requests and replies stay on the original case.
- Record the requester, outstanding items, reply, reminder attempts and final resolution on the case timeline. Confirm that the broker owns the case and the request is still open immediately before each send.

## Acceptance criteria

- With an unanswered assistant request and an unanswered underwriter request, advance a fake clock 24 hours. Expect one reminder per affected case and no duplicate if the worker restarts or retries.
- Reply before the due time. Expect no reminder during review. Resolve the request and advance several days. Expect no further notifications.
- Mark a reply incomplete. Expect future reminders to list outstanding items only. Withdraw the request, close the case or archive it and verify queued reminders are skipped.

## Backend handoff

In [clarify.py](../../server/clarify.py), allow the authorized case underwriter to create a clarification request in addition to the existing assistant action. Track outstanding requests and their replies rather than inferring eligibility from the case status alone. Add a durable request ID and next-due timestamp to the request record. In [worker.py](../../server/worker.py) and [jobs.py](../../server/jobs.py), recheck open request state before sending and deduplicate each case, interval and channel. Keep reminder scheduling separate from retries for the same delivery. Use controlled clocks and provider fakes in tests.

## Open decisions

Confirm time zone or quiet hours, enabled notification channels, and any limit or escalation threshold for long-unanswered requests.
