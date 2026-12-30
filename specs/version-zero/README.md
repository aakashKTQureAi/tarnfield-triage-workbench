# Version 0 · Working backend

[Owner decision](../../PRD.md#version-0) · Complete one connected backend on main. Retain the earlier static site for comparison.

## User need

Run the insurance review with saved submissions, real uploaded evidence and independent accounts. Test the workflow locally before funding providers.

## Scope and behavior

Server-rendered HTML reuses the prototype design and calls the same FastAPI application for all writes. The local launcher starts a private PostgreSQL cluster. A separate test cluster keeps sample workflows out of the user's records. The product database stores original bytes for this version. Supabase object storage and a separate Next.js client remain possible later integrations.

## Acceptance criteria

- Exercise two brokers, two assigned underwriters, assistants, senior and CUO authority, scoped evidence retrieval, release, admin and auditor access.
- Process a synthetic document, preserve replacements and block disputed values. Treat missing AI credentials as unavailable on the staff panel.
- Review external delivery status independently from the broker release. Keep the inference credential in server settings only.

## System impact and verification

See the [runbook](../../README.md), [architecture](../../system.excalidraw) and backend tests. External providers require configuration. The development launcher must stay on loopback.

## Backend walkthrough

1. [Request handling](../../server/http.py) rejects unexpected origins and excessive uploads. [Session dispatch](../../server/post.py) exchanges a one-time challenge for an HTTP-only cookie. Server-side roles come from the database.
2. [Draft intake](../../server/cases.py) saves only whitelisted fields. [Extraction](../../server/documents.py) stores uploaded bytes and their source references. A new file with the same name supersedes the old version without replacing its bytes.
3. [Submission validation](../../server/intake.py) totals insured values, checks required fields and requests confirmation for mismatches. [Assignment](../../server/roles.py) increments a transactional counter once per new submission.
4. [Assessment](../../server/assessment.py) combines dated loss checks and optional model results. A valid AI assessment requires evidence confidence strictly above 0.98 for direct underwriting when other routing checks pass. Fit boundaries remain inclusive for assistant review. [Advisory logic](../../server/advice.py) applies authority rules independently. A missing key yields abstention for ordinary cases and explicit referral where required.
5. [Clarification](../../server/clarify.py) records questions and replies without reassignment. [Reviews](../../server/decision.py) keep separate entries for each authority. The actor, original advice, documents and reason travel together.
6. [Release](../../server/jobs.py) writes one pending handoff and the approved message in a transaction. [The worker](../../server/worker.py) retries pending jobs. Each event is a snapshot. [Access checks](../../server/records.py) run before reading a case or its documents.
7. [Offline review](../../server/training.py) rechecks selected records and stores candidate outcome word counts or historical agreement. This is an experimental baseline. It does not train or deploy an OpenAI model.

## Tested locally

The local test launcher passed 31 Python checks and mypy. An isolated Chrome run created Excel evidence, escalated a $12M case, released the senior quote and read it from the broker account. Eight prototype checks passed separately. Provider tests use mocks. Standalone Gemma text calls passed. Integrated AI, notifications, hosted database and insurer API still need verification. See the [AI provider spec](../ai-provider/README.md). Owner testing is pending.

The broker’s sample buttons use a left-aligned row with a 12 px gap. The Chrome walkthrough checks the desktop gap and wrapping at 390 px.
