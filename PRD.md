# Tarnfield Triage Workbench

Draft · Client brief reviewed · Five client questions answered

Source — Lyzr client brief, “Commercial insurance submission intake and underwriting triage,” opened December 28, 2026. The discovery notes below summarize the fictional client’s replies.

## Problem statement

Tarnfield Commercial Insurance is a fictional insurer selling property and general liability coverage to mid-sized US businesses through independent brokers. Its underwriting assistants and underwriters need to turn broker submissions into information an underwriter can act on. Regulators and internal auditors must be able to reconstruct each decision.

Tarnfield wants agents to prepare submissions while people retain decision authority. Assistants often key submissions before discovering appetite issues. Missing claims history and building details complicate review, and conflicting building values require broker clarification. Stage timings and improvement targets remain unmeasured.

## Scope and success criteria

- Assistants and underwriters can use the workbench daily alongside the existing policy system. The integration method remains open.
- Real agents prepare each submission for an underwriter and provide a recommendation. The build may use synthetic submissions and stand-ins for client systems.
- A person makes every decision to quote, decline or refer.
- For any submission, a reviewer can identify the information used, the recommendation, who decided and why.

The [editable system diagram](system.excalidraw) shows these responsibilities. The following draft specs propose how to meet them. Their acceptance criteria remain open for discussion.

- [Simulated broker email](specs/simulated-email/README.md)
- [Broker upload and draft review](specs/broker-upload/README.md)
- [Round-robin assignment](specs/assignment/README.md)
- [Submission intake and review readiness](specs/intake/README.md)
- [Building value conflicts](specs/building-value-conflicts/README.md)
- [Appetite and human decision](specs/triage/README.md)
- [Decision evidence and policy handoff](specs/audit/README.md)

## Provisional MVP decision

The project owner chose two intake paths for the proof of concept, replacing the upload-only plan. Neither requires access to a real mailbox.

- [Broker upload](specs/broker-upload/README.md) replaces assistant upload. After reading draft PDFs, Excel files and scans, show the broker missing documents and conflicting values with each source. The broker can correct the draft and recheck it before submitting. Keep underwriting rules, risk assessments and recommendations private.
- [Simulated broker email](specs/simulated-email/README.md) demonstrates automatic arrival and assignment. An incoming sample email creates one case with all its attachments without staff uploading them.

**Proposed timing.** Start the manual path’s rotation only on final submission. Draft uploads and rechecks would consume no turns. Whether any unresolved issue blocks submission remains open.

After submission, both paths use the same internal preparation workflow and single-case panel. Broker replies add evidence to the existing case and skip assignment.

The project owner chose [round-robin assignment](specs/assignment/README.md) for the MVP. Each new submission, regardless of file count, goes to the next underwriter in turn. This replaces the earlier plan to leave assignment outside the workbench. Tarnfield’s actual distribution method remains unknown.

The workbench shows [one panel for one submission at a time](specs/intake/README.md). Assistants prepare the submission with agent support. Human underwriters decide whether to quote, decline or refer. Initial assignment does not change quote limits or mandatory referrals. The panel has no queue or manual assignment controls.

### Building value conflicts

The project owner chose a side-by-side comparison in the single-case panel. For example, if the application lists $2M and the spreadsheet lists $3M for the same building, flag the mismatch and label each value with its source. Neither value becomes authoritative by default. After submission, the underwriting assistant can ask the broker which is correct through simulated email only. Drafting and approval steps remain open.

## End-to-end workflow

[Edit in Excalidraw](workflow.excalidraw) · [Open full-size preview](workflow.svg)

Solid green shapes show confirmed practices and requirements. Dashed blue shapes show proposed steps. The sequence is a draft. In particular, the team still needs to decide which gaps should pause review and what the policy system should receive.

![Broker draft review and submission or simulated broker email, round-robin assignment, clarification loop, underwriting authority, human decisions, audit record and proposed policy handoff](workflow.svg)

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

## Delivery and assessment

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

### Assessment

Tool choice is open. Be ready to explain the build. Reviewers assess understanding of users, agent behavior, build quality, presentation and the scope completed.
