# Tarnfield Triage Workbench

Draft · Client brief reviewed · Five client questions answered

Source — Lyzr client brief, “Commercial insurance submission intake and underwriting triage,” opened December 28, 2026. The discovery notes below summarize the fictional client’s replies.

[Investor pitch deck (PDF)](Tarnfield-investor-deck.pdf) — A visual introduction to Tarnfield’s underwriting workflow for investors.

## Problem statement

Tarnfield Commercial Insurance is a fictional insurer selling property and general liability coverage to mid-sized US businesses through independent brokers. Its underwriting assistants and underwriters need to turn broker submissions into information an underwriter can act on. Regulators and internal auditors must be able to reconstruct each decision.

Tarnfield wants agents to prepare submissions while people retain decision authority. Assistants often key submissions before discovering appetite issues. Missing claims history and building details complicate review, and conflicting building values require broker clarification. Stage timings and improvement targets remain unmeasured.

## Scope and success criteria

- Assistants and underwriters can use the workbench daily alongside the existing policy system. The policy system supports creating and reading records. The exact payload remains open.
- Real agents prepare each submission for an underwriter and provide a recommendation. The build may use synthetic submissions and stand-ins for client systems.
- A person makes every decision to quote, decline or refer.
- For any submission, a reviewer can identify the information used, the recommendation, who decided and why.

The [system design (HTML)](system-design.html) documents the hosted reviewer release. The [editable system diagram](system.excalidraw) shows these responsibilities. The following draft specs propose how to meet them. Their acceptance criteria remain open for discussion.

- [Auditor case review](specs/auditor/README.md)
- [Portal roles and access](specs/access/README.md)
- [Broker authentication](specs/broker-authentication/README.md)
- [Broker submission template](specs/broker-template/README.md)
- [Broker upload and draft review](specs/broker-upload/README.md)
- [Clarification history](specs/clarification/README.md)

- [Broker notifications](specs/notifications/README.md)
- [Broker clarification reminders](specs/broker-reminders/README.md)
- [Case archiving](specs/case-archiving/README.md)
- [Case analytics dashboard](specs/case-analytics/README.md)
- [Staff case queue](specs/staff-case-queue/README.md)
- [Reviewer test account](specs/reviewer-access/README.md)
- [Pre-existing reviewer cases](specs/pre-existing-cases/README.md)
- [Broker outcome release](specs/broker-outcome/README.md)
- [Broker case status](specs/broker-status/README.md)
- [Round-robin assignment](specs/assignment/README.md)
- [Submission intake and review readiness](specs/intake/README.md)
- [Building value conflicts](specs/building-value-conflicts/README.md)
- [Optional insurer data setup](specs/insurer-onboarding/README.md)
- [Curated review dataset](specs/review-dataset/README.md)
- [Scoring feedback](specs/scoring-feedback/README.md)
- [Reusable case labels](specs/case-labels/README.md)
- [AI flags for assistant review](specs/assistant-flags/README.md)
- [AI review routing](specs/review-routing/README.md)
- [Editable insurer underwriting rules](specs/underwriting-guide/README.md)
- [Admin AI configuration](specs/ai-configuration/README.md)
- [Similar-case advisory review](specs/precedent-review/README.md)
- [Hybrid case search evaluation](specs/hybrid-case-search/README.md)
- [Document readability before submission](specs/document-readability/README.md)
- [Agent-led broker clarification](specs/agent-follow-up/README.md)
- [AI provider, costs and exact prompts](specs/ai-provider/README.md)
- [Underwriter decision panel](specs/decision-panel/README.md)
- [AI-prefilled staff forms](specs/staff-form-drafts/README.md)
- [Property guide for the demo](specs/property-guide/README.md) (draft)
- [Appetite and human decision](specs/triage/README.md)
- [Policy system handoff](specs/policy-handoff/README.md)
- [Decision evidence and policy handoff](specs/audit/README.md)

## Version 0

The owner authorized [the connected backend](specs/version-zero/README.md) as a complete increment. The earlier browser simulation remains a design reference. For local review FastAPI renders the portal, uses PostgreSQL for state and versioned files, and runs the delivery worker. Login codes and deliveries are local in demo mode. AI requires explicit configuration. See the [setup and token instructions](README.md) and [backend guide](specs/version-zero/functions.md). The first local build uses private PostgreSQL document storage and server-rendered pages. Production providers remain unverified. Code verification uses a separate email code in place of the proposed email verification link. Staff signup starts with an invitation link. The illustrative model choice and call limits are configurable. No paid service or public deployment is implied.

## Interactive prototype

The project owner chose a [runnable UI walkthrough](specs/interactive-prototype/README.md) across all five roles as the first review step. Use browser-only synthetic scenarios and simulated actions. The owner subsequently authorized Version 0. The [local website](README.md) uses static HTML, CSS and JavaScript for this review. The service stack below remains planned. CI should test changes on main and package a reviewable site. Public deployment requires separate setup and approval.

## Provisional MVP decision

The [broker portal](specs/broker-upload/README.md) is the only POC intake channel. Brokers upload PDFs, Excel files and scans, review missing documents and conflicting values with their sources, then correct and recheck their draft. Underwriting rules, risk assessments and recommendations stay private.

Final portal submission creates one case and triggers [round-robin assignment](specs/assignment/README.md) once, regardless of file count. Drafts, rechecks and follow-ups consume no turns. Tarnfield’s actual distribution method remains unknown.

The project owner retired the [simulated email intake proposal](specs/simulated-email/README.md) because the portal already supports broker intake.

The workbench shows [one panel for one submission at a time](specs/intake/README.md). Agents prepare every submission. Any confirmed category of AI flag requires assistant review. Additional score-based routing remains proposed. Human underwriters decide whether to quote, decline or refer. Initial assignment does not change quote limits or mandatory referrals. The sidebar separates workspace links from scoped submissions. Populated stages appear in distinct blocks with counts, and each case card shows its ID and status. Assignment occurs on submission.

### Portal roles and access

A separate assignment card names the assigned underwriter and shows who needs to act next. Submission details group coverage, business and broker contact. The hosted broker view shows progress without staff names.

The project owner approved [five portal roles](specs/access/README.md) for the POC.

- **Broker** is the general portal user and can work only with their own drafts and cases.
- **Underwriting Assistant** reviews exceptions, verifies evidence and requests clarification.
- **Underwriter** makes human quote, decline and referral decisions within the applicable authority level. Senior and Chief Underwriting Officer (CUO) are levels within this role.
- **System Admin** has portal-wide administrative access to create and approve accounts and manage role permissions and authorizations. Administrative access alone grants no underwriting authority.
- On 31 December 2026 the owner requested clearer [staff access controls](specs/access/README.md#staff-access-controls--31-december-2026). Standard staff changes affect real sessions. Shared reviewer identities remain fixed. A labeled example lets reviewers practice without affecting anyone else.
- **Auditor** reconstructs case history for audit review.

Once both email and mobile are verified, the broker immediately receives Broker access without administrator approval. Brokers cannot grant themselves staff roles or permissions. System Admins control staff access. They [invite staff by work email](specs/staff-invitations/README.md) so each recipient gets a signup link for their assigned role. The project owner chose immediate access because delays on time-sensitive submissions could send brokers to competitors.

**Shared case ownership.** Assistants and underwriters may read authorized portions of each other’s work. Neither may edit or delete the other role’s records, even during senior or CUO review. Assistants own preparation findings and clarification. Underwriters own decisions, rationale, terms and release. The panel marks cross-role work read-only and the server enforces the same [draft and record permissions](specs/access/README.md#shared-case-record). Final records and original evidence remain intact.

**Escalation reviews.** On the shared case, each review gets a separate visible row with reviewer, authority level, time, decision or referral destination, rationale and notes, and any evidence references or documents added. Even a higher authority cannot edit, delete or add comments to another reviewer’s row. Retain every entry on the append-only timeline. Mark the current authorized outcome separately from earlier referrals.

**Account experience.** Start with [sign-in](specs/portal-session/README.md). Display the active profile and logout in the upper right. The local walkthrough simulates contact verification and allows switching sample roles.

**Staff notifications.** Underwriters and underwriting assistants have a [notification bell](specs/staff-notifications/README.md) for newly assigned work and relevant case updates. The [broker bell](specs/broker-notifications/README.md) shows unread clarification requests and released outcomes for the broker’s own submissions.

### Auditor case review

The Auditor role is confirmed. Under the [proposed permissions](specs/auditor/README.md), a System Admin grants read-only access to cases within an assigned audit scope. Auditors could reconstruct the evidence available at decision time, model recommendation or abstention, human decision and rationale, and whether the outcome was released to the broker. They could not edit cases, make decisions, send outcomes or change access. Export and the method for defining audit scope remain open.

### Write-once audit log

The project owner requires an [append-only audit log](specs/audit/README.md). Only authorized system processes may append new events. No portal role, including System Admin, can edit or delete an event.

**Correction design.** Append a new event linked to the original, recording the actor, time and reason. Preserve the original event and the evidence available at each decision using stable references to specific document versions.

One [case timeline](specs/clarification/README.md) spans the original submission, each clarification request, broker reply, versioned evidence and reassessment, then the human decision and any later broker release. Every round retains the original case and assignment without advancing the rotation. An authorized auditor can reconstruct the sequence in one place.

### Visual and interaction design

The project owner selected the original Lyzr challenge page at `lyzr-reimagination-role.alpha.site` as the visual reference for all five portal roles. No formal style guide was supplied.

Follow the page’s typography, color palette, spacing, controls and interaction patterns across broker forms, assistant review, underwriting decisions, admin settings and auditor review. During design review, compare representative screens from each role against the reference and check that shared controls behave consistently, including focus, validation and confirmation states.

### Proposed portal wireframes

[Editable Excalidraw board](wireframes/portal.excalidraw) · Ten screens propose a mixed theme inspired by the Lyzr reference. A dark header anchors light panels. Violet highlights actions, teal marks progress and the confidence meter, and amber highlights warnings. Text labels keep meaning clear without color. The controls are illustrative. All documents, scores, values and terms are synthetic examples, with no pricing rule implied.

- **Broker** — [Upload, check and submit](wireframes/broker-draft.svg) · [Track a case and reply](wireframes/broker-track.svg)
- **Underwriting Assistant** — [Verify a flag and request clarification](wireframes/assistant-review.svg)
- **Underwriter** — [Review evidence and record a decision](wireframes/underwriter-decision.svg) · [Review and release the message](wireframes/underwriter-release.svg) · [Compare escalation reviews](wireframes/underwriter-escalation.svg)
- **Auditor** — [Read the case timeline and inspect evidence versions](wireframes/auditor-history.svg) · [Trace the same escalation](wireframes/auditor-escalation.svg)
- **System Admin** — [Manage staff accounts and permissions](wireframes/admin-access.svg) · [Review examples and choose whether to train](wireframes/admin-dataset.svg)

The intake and release examples follow TF-1042. Both escalation views show TF-1076. The broker confirms the $3M value before submitting. Staff request missing claims history. After the reply, the underwriter records a quote before separately choosing Send. The proposed Auditor view assumes read-only access to an authorized case. How audit scope is assigned remains open. The training screen uses separate synthetic cases.

### Broker authentication

The project owner approved [signup with email and mobile number](specs/broker-authentication/README.md). Verify both contacts separately. For subsequent sign-ins, the broker enters both identifiers and then a one-time code sent to the registered mobile. The code verifies phone access only. A separate one-time email verification link at signup is proposed.

Reuse the verified profile contacts at submission. A verified mobile number alone establishes neither WhatsApp availability nor permission to send WhatsApp alerts. Broker access remains limited to the broker’s own cases.

### Broker submission template

**Submission category.** Brokers can choose a category when submitting. Always offer **Other** when none fits. This field is independent of coverage and private staff labels. The category list, required status and whether Other needs explanatory text remain open. No new submission checks apply.

Additional buildings use [separate editable rows](specs/broker-upload/README.md) with live validation and optional contents value. Unsaved broker fields and building rows recover after refresh in the same browser tab.

The project owner approved these [POC template rules](specs/broker-template/README.md). Tarnfield supplied no fixed required-field checklist. Broker-confirmed extracted data satisfies the corresponding field without retyping. After document upload, prefill blank broker draft fields from explicit, unambiguous evidence and show the source. Keep entries editable and preserve broker-entered values. Choosing documents should start reading them immediately and populate relevant fields before broker review. The first slice fills a single building value. Structured extraction and evidence-first draft creation are pending. [Autofill spec](specs/broker-autofill/README.md)

| Stage | Broker information |
| --- | --- |
| Start a draft | Legal business name, coverage type and requested start date |
| Submit any coverage | Keep the draft fields and add broker name, agency, business address, operating locations and a description of operations. Reuse the verified profile email and mobile number and confirm the WhatsApp number with country code. |
| Property | For each building, provide address and use. Include its insured value if covered and the contents value if contents coverage is requested. |
| General liability | Per-occurrence limit, aggregate limit and applicable exposure such as sales, payroll or area |
| Both lines | Complete both coverage sections |
| Optional | Alternate contact, trading name, prior carrier, preferred deductible, notes and extra supporting files |

**Block submission** if required fields are missing or building values conflict. The broker must confirm the correct value for each conflict. Retain both original values and sources with the confirmation.

**Warn and allow submission** when claims history is missing, covers less than five years, is otherwise incomplete or was issued more than 90 days ago. At submission, show every outstanding warning to the assigned underwriter immediately and to the assistant during preparation. A warning does not decide the case.

### Post-submission AI flags

The project owner approved five [assistant review flags](specs/assistant-flags/README.md). After submission, any of these requires underwriting assistant review before human underwriting, regardless of guideline fit.

1. Claims history is missing, incomplete for five years or issued more than 90 days ago.
2. A document is unreadable or an extracted value is uncertain.
3. A discrepancy between documents remains or emerges after draft checks.
4. An unusual detail needs clarification, such as a prior fire with no explanation of repairs.
5. It is unclear which underwriting guideline applies.

Each flag explains the issue, cites the evidence or names what is missing, and suggests a verification step or broker question. A flag alone does not contact the broker, change assignment or decide the case. Portal blockers still apply before submission. Claims warnings allow submission and then trigger assistant review.

**Document scope.** Focus this increment on PDFs and PNG or JPEG images. Parse searchable PDFs locally and send eligible image scans to Gemma. Scanned PDFs that cannot be read locally receive a broker-visible replacement warning before submission. Defer Word support. Excel remains available for broker schedules. [Intake formats](specs/intake/README.md#document-formats)

### Document readability and agent follow-up

During upload, flag unclear files with their names and ask the broker for clearer copies before submitting. Readability is a warning. Brokers can still submit, and the assistant can access all attachments of the flagged case and may ask for a replacement. Version 0 shows the warning after Save draft and check files. Checking on file selection and detecting partly unreadable PDFs are pending. [Readability spec](specs/document-readability/README.md)

The owner wants the AI agent to gather evidence, identify missing details and handle routine broker follow-ups, with assistant requests available for exceptions. Keep follow-up on the original case and preserve human underwriting authority. Agent-led contact is planned. Version 0 still sends requests through the assistant action. [Agent follow-up spec](specs/agent-follow-up/README.md)

### Company underwriting rules

System Admin can publish [company underwriting rules](specs/underwriting-guide/README.md) describing acceptable risks, exclusions, referral conditions, and evidence requirements. New AI verification calls use the latest published version, and case records keep the version used. The insurer guide informs advice while application authority checks and human decisions continue independently.

Auditors can find the guide revision under **Read-only history → Recorded details**. Each successful AI case assessment identifies the published guide it used. Each AI-verified file version keeps its own guide revision. A new evidence check or reassessment loads the latest published guide at the start of the operation. Publishing updated rules preserves previous evidence checks and decisions in their original context.

### AI configuration

System Admin can view the built-in system prompt, publish edits, restore the default, and add, edit or disable reusable written skills for selected AI steps. New AI work uses the published revision and records its identifier. Application checks and human approval remain authoritative. [Admin AI configuration spec](specs/ai-configuration/README.md)


### Review routing

On 31 December 2026 the project owner requested corrections after five synthetic hosted cases. Supply [server freshness checks and broker confirmations](specs/review-routing/README.md) to scoring, prioritize [verified findings in staff drafts](specs/staff-form-drafts/README.md) and distinguish [provider fallback causes](specs/ai-provider/README.md) without logging case data. Keep [source evidence](specs/building-value-conflicts/README.md) intact and derive mandatory referral wording from the enforced tier. Existing decision authority, call limits and referral paths remain unchanged.

The project owner chose two separate internal model signals, each on a 0–1 scale. **Evidence confidence** measures how confident the model is that the material evidence is complete and reliable enough to assess. **Guideline fit** measures how closely the risk matches the underwriting guide. Higher fit is more favorable. It says nothing about certainty. Never average the signals or interpret them as calibrated probabilities. Gemma via OpenRouter is selected for the demo. The original OpenAI path remains available. The owner’s OpenRouter adapter passed a local synthetic case assessment.

**Case panel visibility.** Underwriting assistants, the assigned underwriter and authorized higher-level reviewers must see both signals together throughout escalation. Show unavailable fit explicitly, distinct from a valid zero. Keep both signals out of broker views and alerts.

**Confirmed [review order](specs/review-routing/README.md).** With a valid AI assessment, direct underwriting requires evidence confidence strictly above 0.98, no unresolved flags and an assessable fit. Exactly 0.98 still goes to the assistant. When assessment is impossible, mark fit unavailable. The manual fallback continues to use local checks when AI is unavailable.

For cases meeting the confidence and evidence requirements, apply the fit bands independently.

| Guideline fit | Direction | Review order |
| --- | --- | --- |
| 0 ≤ fit < 0.3 | Negative | Human underwriter directly |
| 0.3 ≤ fit ≤ 0.8 | Middle band | Assistant then human underwriter |
| 0.8 < fit ≤ 1 | Positive | Human underwriter directly |

The assigned underwriter sees all warnings at submission. Neither signal overrides mandatory referrals or authority limits. Only an authorized human underwriter can quote, decline or refer.

### AI model and spending decisions

Use **Gemma 4 26B A4B through OpenRouter pay-as-you-go** for the hosted demo. It passed standalone structured text tests, supports images for the planned scan test, and had lower listed rates than the OpenAI models compared. OpenRouter lets us require schema support from the provider and compare GLM 5.3 Flash through the same API. Keep GLM a comparison candidate. The discussion estimate for 100 submissions was about $0.06 for Gemma, $0.08 for GLM and $0.20 for GPT-6 Luna before fees, using the same assumed token volume. [Decision, assumptions and observed costs](specs/ai-provider/README.md)

Prioritize local parsing of spreadsheets and searchable PDFs. Use vision when scans require it. Bound inputs, outputs and calls, track provider usage, and compare models on cost per usable result, evidence accuracy and schema validity. Keep deterministic routing constraints and human underwriting authority.

The [extraction prompt](specs/ai-provider/README.md#extraction-smoke-test) checks a synthetic $3M value and missing claims report. The [corrected assessment prompt](specs/ai-provider/README.md#corrected-case-assessment-prompt) separates confidence from fit, requires evidence-backed flags, and treats incomplete claims history as a warning that allows submission and triggers assistant review. The owner added the corrected prompt in `score()`. A live synthetic portal submission verified OpenRouter case assessment and explanation. Provider labels were verified with mocks. A standalone synthetic PNG passed structured extraction and returned the insured value. The PNG and JPEG adapter passed mocked tests. Live upload through the portal remains pending. The local regression suite covers both providers with mocks.

**Confirmed fallback when AI is unavailable.** Continue the [manual review flow](specs/review-routing/README.md#manual-flow-when-ai-is-unavailable). Local checks still flag evidence gaps for the underwriting assistant. An otherwise unflagged submission goes to the assigned underwriter without model scores. The human reviewer retains decision authority and applies mandatory referral rules.

### Property guide for the demo

**Proposed for review.** The [property draft](specs/property-guide/README.md) applies the existing assistant workflow to prior fires without repair evidence and material building details or values that remain uncertain after submission. Clarify on the same case. When evidence supports fit, no exception applies and the reviewer has authority, the model may recommend a quote for human review.

**Confirmed by Dana in Q4.** Guide exceptions always require referral. Standard quote authority extends through $10M total insured value, senior authority above $10M through $50M, and higher totals require Chief Underwriting Officer review. Only a human underwriter decides.

### Similar-case advisory review

After the first model assessment, use indexed keyword search to select up to five approved past decisions with matching coverage. Exclude the current case and evaluation holdouts. Use only matching terms and past outcomes as model context. Retain original and revised advice and the selected example references. Skip the second call when there are no matches. The authorized underwriter still records the decision. See the [precedent review spec](specs/precedent-review/README.md).

### Hybrid case search evaluation

The owner chose [automatic combined search](specs/hybrid-case-search/README.md) when embeddings are configured and eligible vectors are ready. Rank keyword and vector matches together and give the existing second advisory pass at most five candidates. The model identifies the relevant subset before reconsidering its advice. If none are useful, preserve the first recommendation. System Admin can switch live retrieval to keyword only or restore automatic hybrid from Training examples → Case search. The setting persists without restarting the portal and applies to new searches. Indexing and offline evaluation remain available. Disabled or unavailable embeddings also fall back to keyword search. Approval, coverage, holdout, human authority and mandatory referral rules still apply. Administrators can compare both rankings offline on held-out submissions.

### Underwriter decision panel

The project owner approved a [single-case decision panel](specs/decision-panel/README.md) showing the case summary, evidence confidence, guideline fit, outstanding warnings, source evidence and assistant findings when available.

A general-purpose LLM writes the summary and explanation from the structured recommendation, recorded reasons and cited evidence. It may not invent reasons or change either score, the recommendation, mandatory rules or the human decision. No text-generation model has been selected.

The [decision panel](specs/decision-panel/README.md) recovers in-progress review fields after refresh in the same tab.

Show the model’s **advisory recommendation** to quote, decline or refer with its reasons. Use labeled violet panels for AI scores, guidance and draft text. Use neutral styling for manual review and clearly label evidence warnings that may include both model flags and evidence checks. Keep the **human decision** separate and pending until an authorized underwriter records the outcome and rationale. A guide exception requires referral. Quote authority limits apply regardless of the recommendation.

Preserve the evidence used, model recommendation and reasons, human decision, decision-maker and rationale together in the audit record, including when the underwriter disagrees.

### AI-prefilled staff forms

Implemented in the local portal. Drafts are prepared when a case enters a review step. Existing cases and failed provider attempts can use **Prepare AI draft**. Staff changes are shown under Training examples for admin review. The offline workflow can reserve a case for evaluation or record approved staff example IDs as training inputs. Model fitting for staff drafts remains open.

The project owner wants AI to prepare [editable staff forms](specs/staff-form-drafts/README.md) for underwriting assistants and authorized underwriters. Assistants review findings or broker questions and explicitly verify or send. Underwriters review suggested decision details and explicitly record a decision. Releasing a final quote or decline still requires the separate Send action. Unsupported fields stay blank, with manual entry available if AI is unavailable. Existing authority and referral checks still apply.

Automatically capture what staff added, changed or removed from the AI draft when they submit the form. Preserve the original suggestion, accepted human version and evidence provenance. These changes become candidates for evaluation or authorized training review, including when the final outcome stays the same. Candidate review, evaluation and training follow the existing access and selection rules.

### Required decision data

The project owner approved these requirements for the POC.

An authorized underwriter must choose an outcome and provide a brief evidence-based rationale. Underwriting assistants verify evidence and handle flags but cannot make the final decision.

| Human choice | Required details |
| --- | --- |
| Quote | Offered coverage, premium, limits, applicable deductible and any conditions |
| Decline | Reason for declining |
| Refer | Reason and destination. The system may fill the destination from the authority rule. |

Automatically record the reviewer, decision time and original model recommendation or explicit abstention. One free-text override comment can also satisfy the rationale requirement when it explains what was verified and why the decision is justified.

### Overrides and curated examples

**Case labels.** Authorized assistants and underwriters, including senior and CUO reviewers, can create, reuse and apply multiple descriptive labels on cases in scope. Each addition records the actor and time separately from review rows. Captured cases can be filtered by these labels. Label limits and governance remain open.

**Training selection.** Automatic labels preserve the capture reason. Authorized reviewers can add or edit descriptive categories, filter by category and date, select multiple cases individually or select all eligible matches. The [proposed selection rules](specs/review-dataset/README.md#date-filter-and-selection) use date added, include all matching pages and show the selected count with Clear selection. Discovery labels never set training targets or approval. Review approval, selection and starting training remain separate actions.

The project owner requires an authorized underwriter who overrides a recommendation to explain in free text what they verified and why their decision is justified. No reason dropdown is required. Authority limits and mandatory referrals still apply. Keep the verbatim audit comment separate from any AI summary extracted for later evaluation.

Automatically collect [review examples](specs/review-dataset/README.md) when a recommendation is contested, even if upheld, or when the model abstains and an underwriter decides. Preserve the original advice or abstention, evidence snapshot or references, human decision and rationale, provenance and review status.

An authorized System Admin or explicitly permitted stakeholder may review, select or exclude individual examples and decline training. Training requires an explicit start and uses only selected examples. Collection and review never update the model, thresholds or deployment automatically.

### Optional insurer data setup

The project owner confirmed that insurers can skip [historical data setup](specs/insurer-onboarding/README.md), start with defaults without history and return later. Only authorized insurer staff may upload their own approved case documents paired with decisions and reasons. Brokers have no access.

Insurers can explicitly choose evaluation alone or opt into training and evaluation. Training fits model parameters. Threshold tuning changes routing cutoffs separately. The training method remains open. Upload never starts training. No candidate model or threshold activates automatically.

**Proposed validation.** Use de-identified demo cases. Assess intake readiness using documented corrections and evaluate guideline fit separately. Decisions and authority referrals provide context only. Validate candidates on held-out cases and seek human approval before adoption.

### Scoring feedback

The [feedback loop](specs/scoring-feedback/README.md) preserves both initial signals, including unavailable fit, alongside the original evidence. Evaluate evidence quality and guideline fit separately. Assistant corrections and underwriting judgments are distinct observations. Neither alone establishes the correct values.

Sampling cases that bypass assistant review, testing candidate thresholds offline and requiring human approval before adoption are proposals. Live feedback never triggers training or automatic changes to routing.

### Broker case status

Brokers must see when their own cases are assigned and how they progress. The [agreed POC timeline](specs/broker-status/README.md) is Submitted → Assigned → Under review → Decision made. When staff ask the broker a question, the case shows **Action needed**. The broker’s reply returns it to **Under review**. Keep staff notes, assessments, rules and recommendations private. Staff names remain private. During referral or escalation the broker sees **Under review**.

### Broker outcome release

The project owner approved a separate [release step](specs/broker-outcome/README.md). Once an authorized underwriter records a final quote or decline, the broker sees **Decision made** without the outcome. The underwriter reviews the broker-facing message and explicitly clicks **Send**. Only then can that broker see the reviewed message and outcome on their own case. The timeline stays at **Decision made**.

Before Send, the recording reviewer can revise the recorded terms, rationale and evidence references. The revision preserves the earlier decision in the case history and regenerates the read-only broker preview from the recorded terms. The disposition stays the same. The message must keep internal reasoning and evidence private. The broker receives an in-app alert on release. External outcome notification channels remain open. Preview, release and policy handoff use the same current decision.

### Policy system handoff

The project owner chose the underwriter’s explicit **Send** on a final quote or decline to trigger [policy record creation](specs/policy-handoff/README.md). Saving a decision or referring a case creates no handoff. Broker release proceeds even when the policy system is down.

Keep the permanent case and append-only audit history in the workbench. Separately, persist one pending handoff per released outcome in the workbench database until policy creation is confirmed. Retry only the policy operation. Reconcile uncertain results before retrying to avoid duplicate records. Never resend the broker message during recovery.

The proposed payload includes the case reference, outcome, rationale and applicable terms. Exact fields, retry timing and cleanup after confirmation remain open.

### Broker notifications

The project owner approved outbound alerts on both email and WhatsApp when the underwriting assistant flags a request for more details. The portal shows **Action needed**. The broker replies on the same case, returning it to **Under review** without reassignment. Neither channel accepts submissions or replies into the workbench. In Version 0, an outstanding warning alone does not send an alert. Planned agent-led contact will extend this workflow as described in the [follow-up spec](specs/agent-follow-up/README.md).

**Broker follow-up reminders.** A clarification request sent by an underwriting assistant or underwriter should be followed up until the broker supplies the requested information. Default to daily reminders as a proposal. Pause while a reply is under review, resume only for outstanding items, and stop on resolution, withdrawal or case closure. Keep the original case and audit trail. Apply the same mechanism to future agent requests. [Reminder behavior and acceptance criteria](specs/broker-reminders/README.md)

### Case archiving

The broker, underwriting assistant and underwriter can manually archive an authorized case after an unanswered request reaches its inactivity limit. The default is seven days. System Admin can configure the portal default, and the three case roles can set a case-specific period. Proposed precedence is case override, then admin default. Preserve evidence and the audit timeline and stop outstanding reminders on archive. [Archive behavior and backend handoff](specs/case-archiving/README.md)

The [notification spec](specs/notifications/README.md) proposes a short alert linking to the portal and a consent and preferences step. Real versus simulated delivery and SMS fallback remain open.

### Building value conflicts

The project owner chose a side-by-side comparison in the single-case panel. For example, if the application lists $2M and the spreadsheet lists $3M for the same building, flag the mismatch and label each value with its source. Neither value becomes authoritative by default. If assistant review reveals a new conflict after submission, the underwriting assistant reviews both sources and can ask the broker which amount is correct. Keep the request and reply on the same portal case with the original evidence and owner. Drafting and approval steps remain open.

## End-to-end workflow

[Edit in Excalidraw](workflow.excalidraw) · [Open full-size preview](workflow.svg)

Solid green shapes show confirmed practices and requirements. Dashed blue shapes show the POC design, including outbound alerts and same-case portal replies. The sequence is a draft. In particular, the team still needs to decide which warnings need staff follow-up and what the policy system should receive.

![Broker signup, login, submission category, draft checks, submission blockers, warnings, round-robin assignment, assistant flags, evidence confidence and guideline fit, email and WhatsApp alerts, portal reply, underwriting authority, human decisions, broker outcome release, audit record, proposed scoped auditor review, policy handoff, private labels, escalation rows and optional training](workflow.svg)

## Client discovery

December 28, 2026 · Dana Whitfield, Head of Underwriting Operations (simulated client). Five questions sent, zero remaining. Questions are verbatim. Answers are summarized.

### Q1 · Processing time

Where does your team lose the most time between receiving a broker submission and making an underwriting decision?

Dana estimates about 45 minutes of assistant work per average submission. Large property schedules can take half a day. Roughly 40% arrive incomplete and 30% fall outside appetite, usually identified after keying. There is no measured breakdown by stage.

### Q2 · Review readiness

For property and general liability, what information must be present before an underwriter can review a submission, and what can wait?

Neither line has a fixed required-versus-deferrable checklist. Tarnfield requests five years of claims history issued within the last 90 days. Claims history and building details are missing most often. An incorrect insured value is the most serious error.

### Q3 · Broker documents

Could you walk us through a typical broker submission, ideally with a redacted example, showing the file formats and whether brokers follow a standard template or use their own layouts?

No redacted sample is available. Most submissions are PDFs and Excel files, with some scans. Applications follow an industry standard, while brokers use their own schedule layouts. Building values often differ between form and schedule. Staff ask the broker which is correct.

### Q4 · Appetite and authority

Which underwriting guidelines and risk factors should we check early for property and general liability, and what examples or thresholds would point an underwriter toward quoting, declining or referring a submission?

A 22-page PDF appetite guide updated quarterly covers accepted industries, building types, states and required referrals. Underwriters can quote up to $10M total insured value, seniors up to $50M. Above $50M goes to the Chief Underwriting Officer. Guide exceptions always require referral. Dana supplied no line-specific thresholds and asked us to draft demo rules.

### Q5 · Audit and handoff

If an auditor revisits a submission six months later, what evidence must they see, especially if a person overrode the recommendation, and what needs to pass into your existing policy system?

Reviewers randomly sample files to reconstruct available information and decision rationale. Staff currently use free-text notes in the policy system, whose API supports creating and reading records. Dana specified neither override requirements nor handoff fields. Six months was a scenario in our question, not a retention rule.

### Case analytics

Underwriting assistants and underwriters can see case analytics for their authorized scope. System Admin can see portal-wide counts. The dashboard shows submitted, active and archived cases, distinct submitting brokers, and stage counts by assigned underwriter. Select a stage bar or case total to list matching submissions with their assigned underwriter. Drafts are excluded. The dashboard reads current case records for totals, stages, assignees and drill-downs. Archived counts reflect stored records. Archive controls are pending. [Analytics spec and backend contract](specs/case-analytics/README.md)

Underwriting staff get **Assigned to me** and **All** case queue tabs. New flagged work is assigned round-robin to active assistants. **All** for regular underwriters shows a limited team-wide list, with full case access governed by existing permissions. The case queue is implemented in Case analytics. Existing unassigned cases remain visible in **All**. [Staff case queue spec](specs/staff-case-queue/README.md)

## Delivery and assessment

**Project owner requirement.** Keep the [public demo](specs/hosting/README.md) functional for a full month, including test access, document storage and live AI. Plan from submission day pending confirmation. The form’s 14-day minimum remains in the checklist.

**Reviewer hosting decision.** The owner approved Render Hobby with one Starter FastAPI web service and a dedicated paid Render Postgres instance sized at 5 GB for the one-month review. The service keeps its server-rendered UI and connects privately to Postgres for case records and document versions. The managed public link uses the existing reviewer test account.

The reviewer release uses the [FastAPI deployment and hosting checklist](specs/hosting/README.md#render-release-setup). Render deployed `59726e2` using the Blueprint and its private database connection. Public readiness and the reviewer sign-in page are verified. Successful sign-in and the live synthetic workflow still need verification.

The project owner implements backend changes with file-by-file guidance from Codex. Codex handles frontend changes, automated tests across the stack, documentation and commit preparation.

The project owner requires small runnable increments on `main`. Each increment includes tests, a backend walkthrough and reproducible verification steps. The owner runs it and confirms before the next increment begins. Follow the [project workflow](AGENTS.md) for documentation, commit limits and diagram maintenance.

### Reviewer test account

The project owner chose a dedicated [reviewer test account](specs/reviewer-access/README.md) in the submission form instead of a separate access-code page. Reviewers enter the supplied credentials on the existing sign-in page and switch among the fixed demo roles in the isolated reviewer workspace. No personal verification is needed. The app separates test data and simulates outbound communications and policy handoff. Keep access working for a month. Local implementation is complete and hosted verification is pending. The workspace includes [six pre-existing cases](specs/pre-existing-cases/README.md) with original synthetic broker documents. Reviewers can also create new submissions using the [upload-ready reviewer test documents](reviewers-test-preferences/README.md) or their own synthetic evidence.

### Submission checklist

**Due Thursday, December 31, 2026 at 5:46 PM local time.** The three-day window allows **one submission only**. Check every link before submitting.

#### Required

- [ ] Provide the live product URL. The form offers an option to add a test account.
- [ ] Provide the GitHub repository URL and document assumptions in the README.
- [ ] Present the product to the Chief Underwriting Officer, compliance lead and two underwriters in a client-facing video of up to 10 minutes. Paste a video link or upload an MP4, MOV or WebM file of up to 500 MB.
- [ ] Provide the LinkedIn profile URL.

#### Optional

- [ ] Attach a résumé as a PDF.
- [ ] Provide a portfolio URL.

#### After submission

- [ ] Keep the live URL and any test account working for 14 days after submission.

### POC evaluation

The project owner confirmed that evaluators choose and submit their own [unseen synthetic commercial insurance cases](specs/evaluation/README.md) and judge the results. They use the normal portal and review workflow for supported property and general liability submissions. There is no fixed two-case script or hardcoded answer. Internal synthetic fixtures serve development and verification only.

Agents must ground findings and recommendations in case evidence. Preserve draft checks and route submitted cases with missing or uncertain material evidence to human review. Only authorized underwriters make final decisions. [Optional insurer model evaluation](specs/insurer-onboarding/README.md) is a separate activity and is never a prerequisite.

### Assessment

Tool choice is open. Be ready to explain the build. Reviewers assess understanding of users, agent behavior, build quality, presentation and the scope completed.
