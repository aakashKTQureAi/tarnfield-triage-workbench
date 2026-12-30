# Reviewer test account

**Status** — Owner selected a test account on the existing sign-in page instead of a separate access-code page. Implemented locally. Hosted deployment and reviewer credentials are still pending.

**PRD** — [Reviewer test account](../../PRD.md#reviewer-test-account)

## Reviewer experience

- Submit the live link and put the dedicated reviewer email and password in the challenge form’s **Add a test account** section. The submission owner shares the credentials.
- Reviewers open the existing sign-in page, enter the test credentials once and pick a demo role. They can switch between Broker, Underwriting assistant, Underwriter, Senior underwriter, Chief Underwriting Officer, Auditor and System Admin from the profile menu. The selected case stays open if the new role can read it.
- The test account requires neither a personal phone number nor an SMS or email challenge. Reviewers can open [six labeled pre-existing cases](../pre-existing-cases/README.md), try an editable sample, or start a synthetic submission. All use the same backend workflow. Email, WhatsApp and policy deliveries are simulated in the reviewer environment.
- Demo data is shared by reviewers using that deployment. Staff identities are fixed so a reviewer acting as demo admin cannot disable another demo role. Normal application deployments retain their own sign-in and permissions.

## Hosting and access controls

- Enable `REVIEWER_DEMO=1` on the reviewer deployment only, with a dedicated `REVIEWER_DATABASE_URL`. The app uses a separate reviewer schema and fixed synthetic identities. Keep hosted `LOCAL_DEMO` unset and configure an HTTPS `BASE_URL`.
- Set `REVIEWER_EMAIL`, `REVIEWER_PASSWORD_SHA256` and a timezone-qualified `REVIEWER_ACCESS_UNTIL` covering the one-month window. Generate a dedicated password with at least 192 random bits. For a secret generated with the helper in the README, set the digest in Render and hand the password to the submission owner through a private channel. The environment values must stay out of Git.
- Limit failed attempts at sign-in. Browser sessions are capped at eight hours and the review deadline. Role changes require a valid reviewer session and rotate the app role session. Logout, credential rotation and expiration revoke access. Case authorization and server-side inference limits still apply.

## Verification

Automated tests use disposable data to check sign-in, role switching, direct-request denial, credential rotation, throttling and a synthetic workflow through broker release and auditor history. Before submitting, verify the exact hosted build from a clean external browser with the submitted credentials and a live synthetic AI request. See the [hosting checklist](../hosting/README.md) and [system design](../../system.excalidraw).
