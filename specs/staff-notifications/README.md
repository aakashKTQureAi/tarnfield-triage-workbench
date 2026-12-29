# Staff notifications

[Owner decision](../../PRD.md#portal-roles-and-access) · Staff need to see new work without scanning every case.

## Scope and behavior

A bell displays unread events within authorized case scope. The single-case prototype proxies recipients by role. Underwriters see assignments, assistant completion and referrals. Assistants see an actionable flag and broker replies. An ordinary clean case requires no assistant action. These event choices are proposed. Staff alerts do not change case state or send external messages.

## Acceptance and verification

A draft has no alerts. Submit the flagged sample, open the assistant bell and select the alert. Focus the case and mark only that item read. A reply adds one new assistant alert. The underwriting inbox retains its own unread count. Check empty, assignment, reply and completion states in the walkthrough test.

## System impact

Use shared case events and separate read state. The demo resets these with the scenario. Production needs per-recipient persistence and authorization, including the appropriate authority level.

Chrome verified per-role unread counts, opening one notification without losing an unsaved note, and new activity after the reply.

## Version 0 status

Scoped database alerts cover assignment, reply and referral. Opening the case marks its alerts read in the connected portal. See the [backend verification report](../version-zero/README.md).
