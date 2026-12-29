# Staff invitations

[Owner decision](../../PRD.md#portal-roles-and-access) · A System Admin supplies the staff name, work email and role. Staff receive a signup link at that address.

## User need

Test how an invited colleague joins the correct account without changing broker self-registration.

## Scope and behavior

Show an invitation preview locally. Keep the invited email and role bound to the invitation. The existing approval step follows signup in this prototype. Only approved staff can use the account. Production delivery and invitation expiry are separate backend work.

## Acceptance criteria

Reject blank, malformed and duplicate addresses, including case variants. A pending invitation cannot be approved until signup. Completing signup leaves the account pending until admin approval.

## System impact and verification

[Staff access](../access/README.md) and the [architecture](../../system.excalidraw) distinguish simulated onboarding from live delivery. The Chrome invitation test covers input validation, signup and approval. No external email is sent.

Verified invited signup with the assigned address, pending approval and successful sign-in with the approved contact details.
