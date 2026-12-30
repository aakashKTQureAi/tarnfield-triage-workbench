# Public demo hosting

[Project owner requirement](../../PRD.md#delivery-and-assessment) · One full month of working access.

## User need

Interviewers can evaluate unseen synthetic submissions while the developer’s computer is offline.

## Scope

Plan for one calendar month from submission, subject to confirmation of dates. Maintain the public HTTPS link, test sign-in, private document access, live inference and review workflow throughout. The challenge requires at least 14 days.

## Behavior

Proposed monthly baseline in USD before tax, messaging, extra compute or overages.

- [Render](https://render.com/hosting/web-apps) static Next.js export and always-on FastAPI service at $7. Validate static export and memory under load.
- [Supabase Pro](https://supabase.com/pricing) from $25 for Postgres and private uploads. Avoid inactivity pauses.
- Start with a proposed $5 AI allowance. Use [Gemma via OpenRouter pay-as-you-go](../ai-provider/README.md#provider-and-cost-decisions). Keep the key server-side. Track usage, limit per account, reserve estimated maximum cost before calls and alert before exhaustion. Require approval for increases. Preserve drafts and report an unavailable assessment if blocked.

The $37 estimate assumes one billing month and adequate quotas. Check billing dates, credentials and remaining AI capacity before submission and regularly during review. Additional billing periods may apply. No automatic cancellation or purchase is scheduled.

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
