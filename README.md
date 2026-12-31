# Tarnfield Triage Workbench

## Version 0

[Open the connected portal](http://127.0.0.1:8766/) · [Backend walkthrough](specs/version-zero/README.md) · [Function guide](specs/version-zero/functions.md) · [System design (HTML)](system-design.html) · [Editable architecture](system.excalidraw)

From this checkout on macOS with uv installed, use two separate commands.

```sh
./run-local.sh test
./run-local.sh
```

The launcher uses Python 3.13 for FastAPI and Python 3.12 for a local PostgreSQL launcher. The database survives application restarts in the ignored .data directory. Tests use a second local cluster. The demo binds only to loopback. It seeds synthetic user accounts and displays verification codes in the browser. Never expose this mode to a network. Use fictitious data.

### Try a case

1. Choose Broker · Alex Brooks. Get the local code and click Continue. Select New submission if you already have a case.
2. Choose Review a conflict to generate two real Excel files. Inspect both sources, confirm $3M to match the form, then submit. The local walkthrough names the assigned sample account. The same case persists across sign-ins.
3. Log out and sign in as Assistant. Open the alert and ask for five years of claims history. Return as Alex and reply. The assistant can then verify evidence or request another clarification. Each request and reply stays on one timeline.
4. Sign in as the assigned underwriter. Record a quote with terms and rationale or decline with a reason. Before Send the broker sees Decision made. After Send the broker sees the reviewed message. In local mode the durable worker simulates the policy receipt.
5. Sign in as Auditor and inspect a case, individual documents, revisions and decision rows. Try Senior referral next. The $12M example requires a senior decision. Use Admin for invitations, delivery history and training examples.

### Connect OpenAI

Copy [.env.example](.env.example) to a private .env only if .env does not already exist. This checkout already has the ignored file. Edit it in your editor. Never paste a secret into chat, client code, a document or a commit.

```dotenv
OPENAI_API_KEY=replace_with_your_project_key
ENABLE_AI=1
OPENAI_MODEL=gpt-5.4-mini
```

Restart the server after changing settings. Use a new synthetic upload. Previous documents are not automatically reprocessed. On a hosted deployment use the host's environment secrets instead. No key is required to run the local workflow.

With AI enabled the service can send document text, scans and selected case or decision details to OpenAI. Only upload authorized material. Both an explicit opt-in and a key are required. Keys stay server-side. No AI request is needed for tests. The service reserves calls before sending, including retries initiated by the user. Defaults are 20 total and 8 per actor for the database lifetime. These are call counts, not a dollar guarantee. Adjust AI_MAX_CALLS and AI_USER_CALLS with care. Monitor actual provider usage. Turn ENABLE_AI back to 0 to disable calls.

Without a key, local parsers read supported Excel and text PDF patterns. No invented AI scores are shown. Image-only scans and unknowns require manual verification. The guide is illustrative. No outcome is issued without a person.

### Compare keyword and hybrid search

In `.env`, set `ENABLE_EMBEDDINGS=1` and use your existing `OPENROUTER_API_KEY`. The default `EMBEDDING_MODEL` is `openai/text-embedding-3-small`. `EMBEDDING_DAILY_CALLS` defaults to 50. Restart with `./run-local.sh`. When approved vectors are ready, live advisory retrieval combines keyword and vector search automatically and lets the model filter the top five. Keyword search remains available if embeddings are unavailable. In **Training examples → Case search → Live precedent search**, admins can switch live search to keyword only and restore automatic hybrid at any time.

In **Training examples**, save eligible approved examples with de-identified search descriptions. Reserve another case for evaluation. In **Compare case search**, choose the held-out case and enter its de-identified description. Grade the pooled results to reveal both rankings. See the [hybrid evaluation spec](specs/hybrid-case-search/README.md).

### Hosted reviewer test account

Use the [reviewer Blueprint](render.yaml) to create the Render Starter service and its private paid Postgres database. The Blueprint sets `REVIEWER_DEMO=1` and wires `REVIEWER_DATABASE_URL`. It uses Render’s HTTPS service URL by default. Keep `LOCAL_DEMO` unset. Supply `REVIEWER_EMAIL`, `REVIEWER_PASSWORD_SHA256`, `REVIEWER_ACCESS_UNTIL` and `OPENROUTER_API_KEY` in Render. Use a timezone-qualified deadline that covers a month. There is no administrator bootstrap in reviewer mode.

Generate the credential privately:

```bash
python -c 'import hashlib, secrets; p = secrets.token_urlsafe(24); print("Reviewer password:", p); print("REVIEWER_PASSWORD_SHA256=" + hashlib.sha256(p.encode()).hexdigest())'
```

Store only the digest in Render. Provide the email and original password through **Add a test account**. Sign in from a fresh browser and verify role switching, synthetic case upload, human approval and simulated release. The **Pre-existing cases** sidebar group contains [six starter cases and their documents](specs/pre-existing-cases/README.md). Download the [reviewer test documents](reviewers-test-preferences/README.md) to try fresh uploads. See the [reviewer access spec](specs/reviewer-access/README.md).

### Hosted integration checklist

Use a separate private PostgreSQL database or a Supabase database connection with schema creation permission. Keep LOCAL_DEMO unset. Set DATABASE_URL, BASE_URL (HTTPS origin without a trailing slash) and the provider settings from the environment example. Use an empty database. Supply ADMIN_NAME, ADMIN_EMAIL and ADMIN_PHONE to a trusted operator shell, run `python -m server.bootstrap` once, then remove those bootstrap values. Do not seed demo accounts in that database.

- Build with Python 3.13 and `python -m pip install -r requirements.txt`. Start with `python -m uvicorn server.main:app --host 0.0.0.0 --port "$PORT" --no-access-log`. Health check path is /health.
- SMTP with STARTTLS sends invitation and verification emails. Twilio uses SMS_FROM for mobile codes and a configured WhatsApp sender including the whatsapp prefix for broker alerts. Confirm sender and template requirements before enabling. Local mode does not send them.
- The proposed policy adapter reads POLICY_URL/{case} before POST to POLICY_URL on 404. It expects a response with case and id, bearer authentication and idempotency by case. Confirm that contract with the actual policy provider. A failed attempt remains pending and retries independently of broker release.
- [Backend CI](.github/workflows/backend.yml) runs database, mypy and Chrome checks. Configure the production environment secret RENDER_DEPLOY_HOOK and disable automatic deploys on Render before manually requesting deployment of a tested main commit. The earlier Pages workflow publishes only the static prototype.

This is a local review build. Production rollout still requires real provider verification, privacy and access review, protected database administration and backups, upload isolation and capacity tests. The default auditor scope is all submitted cases in this single demo insurer. Server sessions enforce role access. Original documents are versioned in PostgreSQL. Keep real customer records out of the demo.

## Earlier static prototype

## Run the local walkthrough

From the main checkout, run the following command and open [the local portal](http://127.0.0.1:8765/).

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory prototype
```

The server only serves static files. Use synthetic data. Reloading, changing scenario or clicking Reset discards edits. The demo holds one submission in memory. It never uploads documents, sends messages or makes live underwriting decisions. The role switcher simulates different views without security enforcement.

## Sign in and try the accounts

Select a sample profile, request the demo code and enter **246810**. The top-right menu shows the active profile and Log out. Use the staff bell to open a case update and mark it read. Changing roles is a testing shortcut. Logging out preserves the current scenario in memory so you can sign back in during a walkthrough. Reloading clears it.

To test invitations, choose System admin, enter a fictional staff name, work email and role, then select Simulate invitation. Open the signup link in the sample email, add a fictional mobile number and complete the code step. Approve the new account. Log out and replace the sample email and mobile with the invited details to test the new account before reloading.

## Try the four examples

| Scenario | Actions | Expected result |
| --- | --- | --- |
| Missing claims report | Pick a building value and submit. Follow the role shortcuts to request details, reply with the sample report and verify it. | The same submission moves through Action needed and Under review. The assistant's finding reaches the underwriter. |
| Ready for quote | Submit, switch to Underwriter, choose Quote or Decline and enter a reason. Record it. Check Broker before and after Send. | The outcome remains hidden until release. |
| Senior referral | Submit the $12M risk. Record a referral with rationale. Enter the senior review evidence and reason. | Two review rows remain visible. Only the second review can release a final outcome. |
| Guideline exception | Submit and inspect the recommendation and authority restriction. | The sample exception requires referral even below $10M. |

Switch to Auditor to inspect the case timeline. System admin has sample staff approvals and training examples. Try selecting all approved cases and then filtering by Claims history. The training controls simulate results only. Synthetic file names and form changes do not drive a real model.

## How the UI works

- [Page shell](prototype/index.html) and [styles](prototype/style.css) define the workspace and responsive navigation.
- [Scenario model](prototype/model.mjs) creates fresh fixtures and calculates sample advice and referral tiers.
- [Browser controller](prototype/app.mjs) draws role views from shared state. Input events update drafts. Form submissions append local history and update the next visible step. Review entries are separate from the released message.
- [Prototype spec](specs/interactive-prototype/README.md) tracks review criteria. The [PRD](PRD.md) describes the larger planned system.

## Tests and delivery

With the local site running, Chrome installed and Node 22 or newer available, run these commands in another terminal.

```sh
npm install --prefix .local-tests --ignore-scripts playwright-core@1.66.1
NODE_PATH="$PWD/.local-tests/node_modules" node --test prototype/model.test.mjs tests/*.cjs
```

The [Actions workflow](.github/workflows/prototype.yml) runs tests on pushes and pull requests to main and packages four static files. To publish the synthetic UI, first enable GitHub Pages with GitHub Actions as its source. Manually run the workflow on main with Publish selected. This publishes only the static demo. Keep real credentials, customer information and backend services out of it.
