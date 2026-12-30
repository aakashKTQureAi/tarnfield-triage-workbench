# Public demo hosting

[Project owner requirement](../../PRD.md#delivery-and-assessment) · One full month of working access.

## User need

Interviewers can evaluate unseen synthetic submissions while the developer’s computer is offline.

## Scope

Plan for one calendar month from submission, subject to confirmation of dates. Maintain the public HTTPS link, test sign-in, private document access, live inference and review workflow throughout. The challenge requires at least 14 days.

## Behavior

Proposed monthly baseline in USD before tax, messaging, extra compute or overages.

- Host the current FastAPI app, including its server-rendered UI, on one always-on [Render web service](https://render.com/docs/deploy-fastapi). Configure the existing health endpoint and validate memory under load.
- Use a separate [Supabase Postgres database](https://supabase.com/docs/guides/database/connecting-to-postgres) for the reviewer environment. The current app stores private document versions in Postgres. Use test data only.
- Start with a proposed $5 AI allowance. Use [Gemma via OpenRouter pay-as-you-go](../ai-provider/README.md#provider-and-cost-decisions). Keep the key server-side. Track usage, limit per account, reserve estimated maximum cost before calls and alert before exhaustion. Require approval for increases. Preserve drafts and report an unavailable assessment if blocked.

The earlier $37 planning estimate excluded messaging, extra compute and additional billing periods. Confirm current pricing and spending limits before provisioning. Use an always-on web service for the review window. Free Render services can sleep. [Render free service limits](https://render.com/docs/free).

## Hosted release prerequisites

- Publish a tested release commit. Reconcile local feature commits and the OpenRouter integration before running GitHub CI and using the Render deployment hook.
- Configure the HTTPS origin and the [reviewer test account](../reviewer-access/README.md) against a dedicated reviewer database. The app seeds its fixed demo roles and skips personal verification for reviewers. Keep deployment secrets in the hosting dashboard.
- Use a separate capped OpenRouter key and app-level call limits. Hosted reviewer mode uses simulated notifications and policy handoff. Verify those states are clear to reviewers.
- Verify the exact hosted build from a separate device, then monitor readiness, provider quotas and reviewer access for one month.

## Acceptance criteria

- Open the link from an external device after inactivity, sign in and submit an unseen synthetic file. Verify live processing and retrieval after a service restart.
- Confirm reviewer access and credential validity through the final day. Verify another broker cannot retrieve those files.
- Test low-budget alerts and concurrent requests against the proposed shared limit.

## System impact

See the [architecture](../../system.excalidraw). Keep any background processing and storage independent of the developer’s laptop.

## Verification

Design only. Check health and run periodic end-to-end smoke tests through the final day. Record actual costs and failures here after deployment.

## Open questions and decisions

Confirm dates, spending authorization, usage assumptions and any separate worker or messaging costs before provisioning.

## Version 0 status

The local launcher and manual deployment workflow are available. No hosted app, paid plan or provider readiness has been verified. See the [backend verification report](../version-zero/README.md).
