# Version 0 · Working backend

[Owner decision](../../PRD.md#version-0) · Complete one connected backend on main. Retain the earlier static site for comparison.

## User need

Run the insurance review with saved submissions, real uploaded evidence and independent accounts. Test the workflow locally before funding providers.

## Scope and behavior

Server-rendered HTML reuses the prototype design and calls the same FastAPI application for all writes. The local launcher starts a private PostgreSQL cluster. A separate test cluster keeps sample workflows out of the user's records. The product database stores original bytes for this version. Supabase object storage and a separate Next.js client remain possible later integrations.

## Acceptance criteria

- Exercise two brokers, two assigned underwriters, assistants, senior and CUO authority, scoped evidence retrieval, release, admin and auditor access.
- Process a synthetic document, preserve replacements and block disputed values. Treat missing AI credentials as unavailable on the staff panel.
- Review external delivery status independently from the broker release. Keep the OpenAI credential in server settings only.

## System impact and verification

See the [runbook](../../README.md), [architecture](../../system.excalidraw) and backend tests. External providers require configuration. The development launcher must stay on loopback.
