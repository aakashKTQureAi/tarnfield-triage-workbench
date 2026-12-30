# Agent-led broker clarification

**Status** — Owner-confirmed direction. Agent-led requests are pending implementation. Assistants can already send manual requests.

**PRD** — [Document readability and agent follow-up](../../PRD.md#document-readability-and-agent-follow-up)

## User need

The broker should get actionable requests for evidence or missing information with fewer manual exchanges initiated by an underwriting assistant.

## Behavior

The AI agent should gather documents and required information, tell the broker what is missing or unclear, and follow up on outstanding items. Prefer giving the broker an actionable request in the draft while they can still fix the case. After submission, the agent should handle routine requests on the existing case. Make the assistant's manual request action available for exceptions, ambiguity or unavailable AI. Keep underwriting decisions with authorized humans.

## Proposed implementation and verification

- Use a structured list of outstanding requirements derived from validated intake checks. Include the missing field or affected file, the requested action and supporting reason.
- Reuse the existing clarification timeline and broker alert delivery. Record who requested each item, including the agent, and what evidence was available. Use a durable request identifier so the agent and assistant cannot send the same request repeatedly. Mark a request resolved when reassessment confirms sufficient evidence.
- Verify that a broker can replace an unreadable file before submitting. If the warning remains at submission, verify that the agent requests one replacement, the broker can reply to the same case, and the assistant can send a separate manual request when needed.

## System impact and open decisions

Agent follow-up extends the [existing clarification workflow](../clarification/README.md). The first increment should use the portal and existing scoped notifications. Confirmation remains open on approval for outbound email and WhatsApp, reminder timing and limits, and criteria for escalating to staff.

Agent-issued requests should reuse the same [reminder lifecycle](../broker-reminders/README.md) as staff-issued requests. An unanswered request can be followed up without a new case or duplicate notification.
