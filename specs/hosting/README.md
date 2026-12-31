# Public demo hosting

[Project owner requirement](../../PRD.md#delivery-and-assessment) · One full month of working access.

## User need

Interviewers can evaluate unseen synthetic submissions while the developer’s computer is offline.

## Scope

Plan for one calendar month from submission, subject to confirmation of dates. Maintain the public HTTPS link, test sign-in, private document access, live inference and review workflow throughout. The challenge requires at least 14 days.

## Behavior

Approved hosting configuration. Monthly estimates are in USD before tax and overages.

- Host the current FastAPI app, including its server-rendered UI, on one always-on [Render web service](https://render.com/docs/deploy-fastapi). Configure the existing health endpoint and validate memory under load.
- Use a dedicated [Render Postgres database](https://render.com/docs/postgresql-creating-connecting) with private network access from the reviewer service. The current app stores private document versions in Postgres. Use test data only.
- Start with a proposed $5 AI allowance. Use [Gemma via OpenRouter pay-as-you-go](../ai-provider/README.md#provider-and-cost-decisions). Keep the key server-side. Track usage, limit per account, reserve estimated maximum cost before calls and alert before exhaustion. Require approval for increases. Preserve drafts and report an unavailable assessment if blocked.

The Render Hobby workspace has no base fee. Starter web compute ($7), Basic Postgres compute ($6) and 5 GB of database storage ($1.50) total $14.50/month. The proposed $5 OpenRouter cap brings the estimate to $19.50. Check checkout pricing before provisioning. [Render Postgres pricing](https://render.com/hosting/postgresql).

## Hosted release prerequisites

- Publish a tested release commit and check GitHub CI before using the Render deployment hook.
- Configure the HTTPS origin and the [reviewer test account](../reviewer-access/README.md) against a dedicated reviewer database. The app seeds its fixed demo roles and skips personal verification for reviewers. Keep deployment secrets in the hosting dashboard.
- Use a separate capped OpenRouter key and app-level call limits. Hosted reviewer mode uses simulated notifications and policy handoff. Verify those states are clear to reviewers.
- Verify the exact hosted build from a separate device, then monitor readiness, provider quotas and reviewer access for one month.

## Render release setup

The [reviewer Blueprint](../../render.yaml) defines a Starter web service using the existing FastAPI UI, Python 3.13 and the `/health` check, plus a 5 GB paid Basic Postgres instance. Render places both resources in its default region. The database allows connections from the private network. Automatic deploys are disabled. The startup command uses the Render HTTPS URL unless `BASE_URL` is set. Supply secrets directly to Render. Leave `LOCAL_DEMO` unset.

Render sets `REVIEWER_DATABASE_URL` from the database’s private connection string. The app creates its isolated reviewer schema during startup. Set `REVIEWER_EMAIL`, `REVIEWER_PASSWORD_SHA256`, `REVIEWER_ACCESS_UNTIL` and `OPENROUTER_API_KEY`. Use the owner-approved one-month deadline and a dedicated provider key with an approved spend cap. Confirm the app-level call allowances against the expected reviewer volume.

Publish the release to GitHub after reviewing the local OpenRouter changes and outgoing commits. Create the Render Blueprint only after confirming the workspace and cost. Configure the optional GitHub release workflow hook in the production environment after the Render service exists. Exercise a full case on the public HTTPS URL using the real reviewer credentials before sharing it. [Render Blueprint configuration](https://render.com/docs/blueprint-spec).

## Acceptance criteria

- Open the link from an external device after inactivity, sign in and submit an unseen synthetic file. Verify live processing and retrieval after a service restart.
- Confirm reviewer access and credential validity through the final day. Verify another broker cannot retrieve those files.
- Test low-budget alerts and concurrent requests against the proposed shared limit.

## System impact

See the [architecture](../../system.excalidraw). Keep any background processing and storage independent of the developer’s laptop.

## Verification

GitHub backend CI and prototype CI passed for `59726e2`. Render built that commit, and the first startup rejected an invalid reviewer password digest. The service went live after the digest was corrected and the same commit was redeployed. Public `/health` returned `{"status":"ready"}` and the HTTPS reviewer sign-in page loaded. Successful sign-in, live inference and the hosted synthetic workflow still need verification. [Render deploy](https://dashboard.render.com/web/srv-dcqumbjl550s73d2rv8g/deploys/dep-dcquppijnfac738obvgg)

## Open questions and decisions

Confirm the review start and end dates and check the workspace credit balance before provisioning.

## Version 0 status

The local launcher and manual deployment workflow are available. The hosted Starter web service and dedicated Postgres database are in use for the reviewer demo. Provider readiness still needs a live synthetic request. See the [backend verification report](../version-zero/README.md).
