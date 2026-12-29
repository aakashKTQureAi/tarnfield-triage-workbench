# Interactive portal walkthrough

[Owner decision](../../PRD.md#interactive-prototype) · Review the whole UI before connecting the backend.

## User need

Try the broker and staff experience with repeatable sample submissions. Keep the first review independent of hosting, API keys and real customer data.

## Scope

A local browser-only website models the five roles. Sign-in, registration, the profile menu and staff notifications are simulated. A role switcher allows testing all views. No network submission, actual file processing, AI inference, broker contact, policy creation or training occurs. Use synthetic data only.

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

## Local verification results

Eight automated tests passed with Node and Chrome. Checked independent fixtures, exact authority boundaries, private drafts, role navigation, reset, missing-report reply, quote visibility before and after release, decline, both referral scenarios, admin filtering, selected counts and phone-width overflow in staff and broker views. The Actions file passed actionlint locally. Remote CI and deployment are untested.

The first review uses static HTML, CSS and JavaScript modules. All values and authority decisions are synthetic. Scenarios drive results even if file names or business data change. No real accounts, persistent records, upload parsing, notifications or external integrations are active. Owner review remains pending.

Shared dropdowns use a vertically centered chevron inset 13 px from the right with 40 px reserved for the indicator. Verified in Chrome on desktop and phone widths and against the dark scenario picker. All five tests passed. Forced colors use the native control.
