# Broker authentication

[POC decision](../../PRD.md#broker-authentication) · Project owner direction

## User need

Brokers need access to their own drafts, submission statuses and clarification requests without re-entering contact details on every submission.

## Agreed behavior

- Sign up with email and mobile number. Verify both contacts independently. Entering the identifiers alone does not sign the broker in.
- For login, enter both registered identifiers, then supply the one-time code sent to that account’s registered mobile. A successful code verifies access to the phone only.
- Limit access to the broker’s own [drafts](../broker-upload/README.md), cases and [status updates](../broker-status/README.md), including when following an alert link.
- Reuse verified contacts on the [submission template](../broker-template/README.md). Confirm the WhatsApp destination with country code separately. Phone verification establishes neither WhatsApp availability nor [notification consent](../notifications/README.md).

A [System Admin](../access/README.md) can create and approve accounts. Which signups require approval remains open. Verifying contacts does not grant internal roles or underwriting authority.

## Proposed email verification

At signup, send a one-time verification link to the supplied email. Following it verifies that address only. Track email and phone verification separately. The link is a proposed mechanism for the agreed email verification requirement.

## Acceptance examples and verification plan

Use two synthetic profiles and test delivery channels. No real messages are required for verification.

1. Complete only the mobile code step. Email verification remains outstanding and WhatsApp availability and consent remain unknown.
2. Under the proposed link flow, verify only email on a fresh profile. The mobile remains unverified. Reusing the link cannot verify another account.
3. With both contacts verified, enter the matching pair and complete the mobile code challenge. An incorrect or already used code must not sign the broker in.
4. Open a new submission and verify profile contact reuse. Follow a link to another broker’s case and confirm no case information is exposed.

## System impact and open questions

See the [portal workflow](../../workflow.excalidraw). How should first-time mobile verification and changes to contact details work? How should the POC deliver test codes and verification links? No implementation has been tested.
