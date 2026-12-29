# Version 0 function guide

Each entry links to the definition. Main operations handle a user or service action. Helpers support those actions. Signatures show the actual inputs and return types.

## Actions

- [action](../../server/actions.py#L11) · `action(db: DB, user: Row, f: Row, files: list[tuple[str, bytes]], selected: list[str]) → str` · @main Dispatch a validated session form inside its transaction. Return the destination after enforcing access.

## Admin

- [admin](../../server/admin.py#L6) · `admin(request: Request, db: DB, user: Row, q: Row) → Response` · @helper Load staff, policy delivery and optional dataset information for a verified administrator.

## Advice

- [next_tier](../../server/advice.py#L5) · `next_tier(s: Row) → int` · @helper Return the required tier index from total insured value and confirmed exception, inclusive at each ceiling.
- [advise](../../server/advice.py#L9) · `advise(s: Row) → None` · @helper Set advisory disposition and reasons for this snapshot. Human approval and authority stay independent.

## Ai

- [reserve](../../server/ai.py#L21) · `reserve(email: str) → None` · @helper Commit a project and account reservation before contacting the model. Fail closed at configured call limits.
- [infer](../../server/ai.py#L29) · `infer(email: str, items: list[Any], schema: type[BaseModel]) → Any` · @helper Reserve a call then return validated structured output from OpenAI. Fail on refusal, timeout or missing output.

## Analysis

- [generate](../../server/analysis.py#L16) · `generate(actor: str, instruction: str, inputs: Row, schema: type[BaseModel]) → Row` · @helper Request a bounded structured result using selected facts. Return an empty mapping on failure or disabled AI.
- [score](../../server/analysis.py#L27) · `score(s: Row, docs: list[Row]) → Row` · @helper Assess the entire submission using active evidence and coverage. Return validated signals or abstain.
- [explain](../../server/analysis.py#L37) · `explain(s: Row, actor: str) → None` · @helper Store separate advisory prose from already fixed advice, reasons and evidence. Never mutate the decision.

## Assessment

- [assess](../../server/assessment.py#L7) · `assess(s: Row) → None` · @main Recompute warnings and independent evidence and fit signals from active evidence. Mutates case without deciding.

## Auth

- [email_of](../../server/auth.py#L6) · `email_of(value: str) → str` · @helper Normalize a submitted address or reject invalid signup and invitation recipients.
- [current](../../server/auth.py#L12) · `current(db: DB, token: str) → Row` · @helper Look up an active user by unexpired session cookie. Return an empty mapping when signed out.
- [begin](../../server/auth.py#L17) · `begin(db: DB, f: Row) → Row` · @main Start mobile verification for a login or signup. Save challenge, send codes and return local-only previews.
- [challenge](../../server/auth.py#L35) · `challenge(db: DB, email: str, phone: str, profile: Row) → Row` · @helper Store an expiring mobile code and optional separate email check. Return only permitted challenge fields.

## Bootstrap

- [bootstrap](../../server/bootstrap.py#L6) · `bootstrap() → None` · @main Seed one admin from operator-supplied identity settings. Refuse an occupied database or demo runtime.

## Cases

- [draft](../../server/cases.py#L10) · `draft(db: DB, user: Row, f: Row, files: list[tuple[str, bytes]], row: Row | None=None) → str` · @main Save or submit an owned draft with optional evidence. Return its stable identifier or reject invalid transitions.

## Clarify

- [clarify](../../server/clarify.py#L9) · `clarify(db: DB, user: Row, row: Row, f: Row, files: list[tuple[str, bytes]]) → None` · @main Append assistant requests, broker replies or findings to a locked case. Keep ownership and recheck evidence.

## Db

- [require](../../server/db.py#L18) · `require(ok: object, message: str='Access denied', status: int=403) → None` · @helper Guard requests. Raise an HTTP error with the supplied detail/status on a false condition.
- [uid](../../server/db.py#L23) · `uid() → str` · @helper Return a fresh opaque ID for storage or sessions. No input or writes.
- [connect](../../server/db.py#L27) · `connect() → DB` · @helper Open a transaction-capable connection from environment or the local launcher. Fail on missing configuration.
- [initialize](../../server/db.py#L36) · `initialize() → None` · @main Initialize isolated tables from packaged SQL and local-only sample accounts. Database errors stop startup.

## Decision

- [decide](../../server/decision.py#L9) · `decide(db: DB, user: Row, row: Row, f: Row, files: list[tuple[str, bytes]]) → None` · @main Enforce authority on a scoped locked case. Append one immutable review and route it without releasing it.

## Documents

- [attach](../../server/documents.py#L8) · `attach(db: DB, user: Row, row: Row, uploads: list[tuple[str, bytes]]) → None` · @helper Validate and append immutable file versions to a locked case. Abort all changes if parsing fails.

## Download

- [document](../../server/download.py#L5) · `document(db: DB, user: Row, did: str) → Response` · @main Stream a stored evidence version by ID after case and role checks. Return 404 outside the caller's scope.

## Examples

- [capture](../../server/examples.py#L5) · `capture(db: DB, row: Row, review: Row, f: Row) → None` · @helper Save an abstention or contested recommendation with the original review snapshot. No automatic training.
- [add_label](../../server/examples.py#L22) · `add_label(db: DB, user: Row, row: Row, tag: str) → None` · @main Append a short internal label with attribution to a scoped case and associated dataset entries.
- [moderate](../../server/examples.py#L31) · `moderate(db: DB, user: Row, f: Row) → None` · @main Save admin approval and category edits for one example. Preserve capture and immutable evidence.

## Extract

- [read_pages](../../server/extract.py#L8) · `read_pages(content: bytes) → tuple[str, list[str]]` · @helper Decode bounded PDF, Excel or image bytes. Return detected MIME type and referenced text. Reject bad formats.

## Facts

- [facts](../../server/facts.py#L5) · `facts(lines: list[str]) → Row` · @helper Parse referenced text into provisional building values, loss history and flags. Return facts without guessing gaps.
- [recent](../../server/facts.py#L25) · `recent(f: Row) → bool` · @helper Return true for five-year history issued 0–90 days ago. Invalid dates count as missing evidence.

## History

- [historical](../../server/history.py#L7) · `historical(db: DB, user: Row, f: Row, files: list[tuple[str, bytes]]) → None` · @main Import authorized insurer documents and historical decisions into unreviewed examples only.

## Http

- [routes](../../server/http.py#L11) · `routes(app: FastAPI) → None` · @helper Install request guards and form handlers on the provided application. No return.
- [secure](../../server/http.py#L14) · `secure(req: Request, call_next: Any) → Response` · @helper Enforce host, origin and body limits before dispatch. Return an uncached browser response.
- [problem](../../server/http.py#L31) · `problem(req: Request, exc: HTTPException) → Response` · @helper Render an HTTP validation error for a request. Preserve the status code.
- [submit](../../server/http.py#L38) · `submit(request: Request) → Response` · @main Bound the uploaded files and run blocking database work off the ASGI loop. Return page or redirect.

## Intake

- [dollars](../../server/intake.py#L6) · `dollars(value: str) → int` · @helper Convert a whole-dollar field to a bounded integer. Missing or invalid values return zero.
- [details](../../server/intake.py#L11) · `details(s: Row, f: Row) → None` · @helper Validate draft basics and copy only broker-editable fields into case state. Raise on malformed data.
- [values](../../server/intake.py#L21) · `values(s: Row) → list[Row]` · @helper Return active sourced building amounts from the broker files in a case.
- [validate](../../server/intake.py#L25) · `validate(s: Row, f: Row) → None` · @helper Require submission data, preserving confirmed choices. Reject unresolved conflicts or missing fields.
- [schedule](../../server/intake.py#L43) · `schedule(text: str) → list[Row]` · @helper Validate optional additional building rows. Return normalized locations and values or a row-specific error.

## Jobs

- [release](../../server/jobs.py#L8) · `release(db: DB, user: Row, row: Row, message: str) → None` · @main Release a reviewed message once and atomically enqueue a policy record. Require the final reviewer.
- [deliver](../../server/jobs.py#L19) · `deliver(job: Row) → str` · @helper Deliver a queued alert or read-before-create by case ID. Return a receipt. Raise on unconfirmed delivery.

## Main

- [lifespan](../../server/main.py#L14) · `lifespan(app: FastAPI) → AsyncIterator[None]` · @helper Initialize storage and start the durable delivery loop for the app lifespan. Stop on shutdown.
- [home](../../server/main.py#L29) · `home(request: Request) → Response` · @main Return login, invited signup or the scoped workspace for a browser request.
- [evidence](../../server/main.py#L41) · `evidence(request: Request, did: str) → Response` · @main Resolve a session and return protected evidence bytes for a document ID.
- [health](../../server/main.py#L53) · `health() → dict[str, str]` · @main Probe PostgreSQL connectivity for local or hosted checks. Return readiness without secrets.

## Messages

- [mail](../../server/messages.py#L8) · `mail(recipient: str, subject: str, body: str) → None` · @helper Deliver plain text email via authenticated STARTTLS using environment settings. Local mode never sends.
- [mobile](../../server/messages.py#L22) · `mobile(recipient: str, body: str, whatsapp: bool=False) → None` · @helper Send one SMS or WhatsApp alert via configured Twilio sender. No local delivery. Raise on provider failure.

## Post

- [post](../../server/post.py#L9) · `post(request: Request, f: Row, files: list[tuple[str, bytes]], selected: list[str]) → Response` · @main Process parsed form fields, documents and selection in a transaction. Rotate sessions on successful login.

## Records

- [event](../../server/records.py#L4) · `event(db: DB, user: Row, kind: str, details: Row, cid: str | None=None) → None` · @helper Append an attributed copy of details for a case or admin action in the caller's transaction.
- [visible](../../server/records.py#L9) · `visible(user: Row, row: Row) → bool` · @helper Return whether a case row is in scope for a session user. Restrict drafts to their broker.
- [get_case](../../server/records.py#L23) · `get_case(db: DB, user: Row, cid: str, lock: bool=False) → Row` · @helper Fetch a scoped case by ID with optional exclusive update lock. Deny missing and forbidden IDs identically.
- [save](../../server/records.py#L32) · `save(db: DB, user: Row, row: Row, kind: str) → None` · @helper Save a locked case, increment its version and append a point-in-time event. No separate commit.

## Roles

- [assign](../../server/roles.py#L3) · `assign(db: DB) → str` · @helper Allocate the next active standard reviewer in one transaction. Fail when no staff can accept work.
- [alert](../../server/roles.py#L12) · `alert(db: DB, row: Row, target: str, message: str) → None` · @helper Add unread events for an assigned reviewer or active staff tier. No delivery outside the database.
- [labels](../../server/roles.py#L17) · `labels(db: DB) → list[str]` · @helper List unique labels from submitted cases for the internal picker. No arguments beyond the database.

## Samples

- [workbook](../../server/samples.py#L8) · `workbook(rows: list[list[object]]) → bytes` · @helper Encode sample rows as an in-memory Excel workbook, returning genuine file bytes.
- [sample](../../server/samples.py#L17) · `sample(db: DB, user: Row, name: str) → str` · @main Save a named local scenario as a real editable broker draft using generated evidence. Return case ID.

## Staff

- [staff_change](../../server/staff.py#L7) · `staff_change(db: DB, user: Row, f: Row) → str` · @main Process admin invites, permission changes and suspensions. Revoke stale sessions and return a status.

## Training

- [filtered](../../server/training.py#L7) · `filtered(db: DB, q: Row) → list[Row]` · @helper Fetch cases matching inclusive added dates and exact tag or capture reason. Return examples for authorized admin.
- [run](../../server/training.py#L14) · `run(db: DB, user: Row, f: Row, selected: list[str]) → None` · @main Recheck exact approved IDs, then evaluate recorded advice or fit a separate offline term-frequency baseline.

## Verify

- [verify](../../server/verify.py#L3) · `verify(db: DB, f: Row) → tuple[str, str]` · @main Consume a locked challenge and supplied codes. Return a new session and message or a retry/pending message.

## Views

- [page](../../server/views.py#L14) · `page(request: Request, name: str, **fields: Any) → Response` · @helper Return escaped server-rendered HTML for a template and context, with environment-appropriate demo cues.
- [workspace](../../server/views.py#L19) · `workspace(request: Request, db: DB, user: Row) → Response` · @main Resolve authorized case, alerts and timeline for a signed-in request. Return only the caller's rendered view.

## Vision

- [enrich](../../server/vision.py#L13) · `enrich(email: str, content: bytes, mime: str, lines: list[str], base: Row) → Row` · @helper Supplement local facts with a bounded text or vision request. Return conservative flags on failure.

## Worker

- [attempt](../../server/worker.py#L6) · `attempt() → bool` · @main Lock one due job. Append success or retry metadata without replaying release. Return whether work was found.
- [worker](../../server/worker.py#L26) · `worker() → None` · @helper Run durable deliveries until cancelled. Recover from transient database outages. No inputs or return.
