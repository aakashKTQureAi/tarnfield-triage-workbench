# Broker notifications

[Approved POC behavior](../../PRD.md#broker-notifications) · Project owner decision

## User need

Brokers need to know when staff require more information and where to respond without exposing private underwriting details.

## Agreed behavior

At [final submission](../broker-template/README.md), reuse the broker’s [verified profile](../broker-authentication/README.md) email and mobile. Confirm a WhatsApp number including country code. Mobile verification does not establish WhatsApp availability or consent. When an underwriting assistant flags a request for details, set [Action needed](../broker-status/README.md) and alert that case’s broker by both email and WhatsApp. In Version 0, a warning alone does not send a request. See the planned [agent-led follow-up](../agent-follow-up/README.md) for routine post-submission requests.

Both channels are outbound only. The broker reads the question and replies in the portal on the same case. Restore Under review and preserve the owner, original evidence and reply. No extra rotation turn is consumed. The [retired email intake](../simulated-email/README.md) remains out of scope.

These channels apply to clarification requests only. [Final outcome release](../broker-outcome/README.md) requires explicit underwriter action. Its notification channels remain open.

For every [clarification round](../clarification/README.md), append the request, reply, evidence references and reassessment to the original case history. Repeated exchanges never create another case or consume an assignment turn.

## Proposed alert and preferences

Use a minimal alert such as “Action needed on your submission. Sign in to the broker portal to respond.” Include a link to the case that requires authentication and an ownership check even after login. Keep documents, disputed values, internal notes, evidence confidence, guideline fit, rules, risk assessments, recommendations and outcomes out of the alert.

Offer a consent and notification preferences step when collecting contact details. Decide how declined consent or channel preferences affect delivery before enabling real messages.

## Acceptance examples and verification plan

1. Submit with a stale claims report. Both staff roles see the warning. The [claims flag](../assistant-flags/README.md) requires assistant review. No request or alert fires.
2. Have the assistant flag a request for an updated report. Verify Action needed and an outbound alert for each channel to the submitting broker. Use test doubles for verification without contacting anyone.
3. Verify a different broker cannot view the request. Reply as the submitting broker in the portal. Check Under review, the original case and owner, and no new assignment.
4. Verify incoming email or WhatsApp messages cannot create cases or advance review.

See the [workflow](../../workflow.excalidraw).

## Open questions

Should delivery be simulated or live for the POC? Should SMS be a fallback? How should consent, preferences, failed delivery and request approval work?

## Version 0 status

Requests enqueue email and WhatsApp jobs. External delivery requires verified provider configuration. Local receipts are simulated. See the [backend verification report](../version-zero/README.md).

The owner confirmed [follow-up reminders](../broker-reminders/README.md) for outstanding assistant and underwriter requests. Daily is proposed. Version 0 queues the initial alert only.
