# Reviewer access gate

**Status** — Requested for the hosted reviewer demo. Proposed behavior is documented here. Implementation and hosted verification are pending.

**PRD** — [Reviewer access](../../PRD.md#reviewer-access-before-sign-in)

## User need

The project owner wants to email evaluators a code that lets them reach sign-in without allowing casual visitors to start authentication, upload files or consume demo AI credits.

## Proposed behavior

- The hosted link opens an access-code page. Accept a long, random code in a server-validated form over HTTPS. Keep codes out of URLs, the frontend bundle, Git and logs. Prefer individual codes that can be revoked independently. A shared high-entropy invite code is a simpler option if the submission process requires it.
- After successful entry, grant a short-lived, revocable access session in a Secure, HttpOnly cookie. Keep the existing sign-in and per-role authorization. Treat code access as eligibility to reach sign-in, without granting any case or staff role.
- Reject direct requests to sign-in, signup, uploads, document routes and paid processing without a valid gate session. Rate-limit failed entry attempts and code issuance paths server-side. Allow health checks to report readiness without disclosing data.
- Keep reviewer access available for the one-month review window. Apply server-side per-account and shared usage limits plus a dedicated provider key with a credit limit. Preserve manual review when the AI allowance is used up.

## Acceptance criteria

- A new browser sees the gate. Direct requests to protected pages and endpoints cannot create accounts, access files or trigger model calls before valid code entry and role sign-in.
- The emailed code unlocks sign-in from an external device. Verify wrong, repeated, expired and revoked codes, session expiry, logout and role boundaries. Revoke one individual code without interrupting the other reviewers.
- Exhaust the inference allowance with synthetic data and verify that the app preserves submissions and continues manual processing without additional paid requests.
- Preserve the existing local demo experience. Verify a reviewer can exercise the full hosted workflow after a service restart and on the final access day.

## System impact

The hosted access boundary precedes authentication. The application still enforces role authorization and model usage limits independently. See the [hosting spec](../hosting/README.md) and [editable architecture](../../system.excalidraw).
