# Admin AI configuration

**Source** — Project owner requested an editable system prompt, a visible default, and reusable skills managed in the admin UI.
**PRD** — [AI configuration](../../PRD.md#ai-configuration)

## User need

Insurer admins need to tune how Tarnfield reads documents, assesses evidence and writes advisory text without a code deployment.

## Scope and behavior

- Open **System Admin → AI configuration**. The editor starts with the built-in system prompt. Publish edits to change the effective prompt for new AI work. Clear the editor and publish to restore the default. While a custom prompt is active, the built-in prompt remains available under **View default prompt**.
- Create or edit named skills as written instructions. Select all AI steps or one of document verification, case assessment, staff drafts, precedent comparison and advisory explanation. Enable or disable each skill independently.
- Each publication appends a configuration version with actor and time. Concurrent edits to an obsolete version are rejected. An operation uses its pinned revision and AI evidence and case records reference it by ID. Previously stored advice and decisions stay tied to their original records.
- The application keeps its task requirements, output validation, authority checks and mandatory referrals. System prompt and skills are internal. Insurer risk rules are maintained in the [underwriting guide](../underwriting-guide/README.md).

## Acceptance criteria

- An admin can read, edit, publish and restore the default. Another portal role cannot view or publish the configuration.
- A document-only skill appears in the next document AI request and is absent from staff drafting. Disabling it applies to new work. A previously pinned revision still resolves to its prior instructions.
- An administrator edit cannot change case access, activate tools, approve a decision or bypass deterministic referral checks.

## System impact and verification

[Configuration storage](../../server/ai_configuration.py) validates and publishes a new revision. The [prompt composer](../../server/ai_prompt.py) combines the fixed task with the active system prompt and matching enabled skills. See the [system diagram](../../system.excalidraw). All 94 tests and type checks passed. Tests cover admin rights, stale revisions, default restoration, scoped and disabled skills, prior versions, and the document and case assessment provider requests using simulated responses. Chrome verified the editable default prompt and skill controls.
