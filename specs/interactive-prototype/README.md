# Interactive portal walkthrough

[Owner decision](../../PRD.md#interactive-prototype) · Review the whole UI before connecting the backend.

## User need

Try the broker and staff experience with repeatable sample submissions. Keep the first review independent of hosting, API keys and real customer data.

## Scope

A local browser-only website models the five roles. The role switcher and example scenarios replace authentication for this walkthrough. No network submission, actual file processing, AI inference, broker contact, policy creation or training occurs. Use synthetic data only.

## Behavior

- Broker checks a prefilled submission, chooses a category, resolves any conflicting values, submits, tracks progress and replies to clarification.
- Assistant examines flagged evidence, adds labels and requests clarification. Underwriters see separate evidence and fit signals, record a reasoned decision, refer above their authority and explicitly release final messages.
- Auditor reads the sequence on the original case. Admin manages sample access and filters and selects approved training examples. The browser simulates permission boundaries only.
- Reset restores the selected example. Use another example to explore a different path.

## Acceptance criteria

Try a missing report and broker reply, a clean quote, a decline with rationale and a senior referral. Verify the broker cannot see an unsent outcome. Check earlier review rows survive escalation and excluded examples stay out of training.

## System impact

[Architecture](../../system.excalidraw) distinguishes the browser simulation from the planned service stack. Keep the existing workflow and editable wireframes as design references.

## Verification

Run the [local site](../../README.md) and exercise each path. Owner verification pending.

## Open questions and decisions

Confirm layout and workflow before implementing server-side functionality.
