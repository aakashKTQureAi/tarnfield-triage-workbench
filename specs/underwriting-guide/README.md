# Editable insurer underwriting rules

**Status** — Implemented locally. [PRD](../../PRD.md#company-underwriting-rules)

## Behavior

System Admin publishes the insurer’s free-text rules in **Administration → Underwriting rules**. Use this field for acceptable risks, exclusions, referral conditions, and evidence needed to verify a case. The editor accepts up to 6,000 characters. An empty publication restores the built-in guidance.

Each publication stores a new immutable version with its author and timestamp. New draft checks, submission assessments, broker replies and assistant verifications load the latest version. This version is included as insurer-policy context in AI document verification when the provider is called, in case assessment, and in subsequent advisory and staff drafting based on that snapshot. The evidence record and AI assessment preserve the applicable version. Previously recorded decisions retain their original context.

Guide text is internal. The application checks mandatory referrals, authority limits and human approval separately from model guidance. The model cites applicable rules and flags ambiguity. Local evidence checks use the built-in rules when AI is unavailable. The demo continues to avoid paid model calls while preloading starter cases.

## Audit and freshness

Auditors can open a submitted case and expand **Read-only history → Recorded details** for the relevant event. The case snapshot identifies the published guide used for a successful case assessment. AI-verified file versions preserve their own guide revision. A local-only read has no AI verification version. During a manual staff-draft retry from an existing assessment, the narrative is based on that case snapshot.

A new evidence check or reassessment reads the latest published guide at the start of the operation. Publishing a guide does not reprocess earlier files or decisions automatically. Keep original version references for audit and use fresh evidence checks to assess under newly published rules.

## Verification

Tests verify role authorization, new guide publications, versioning across document upload and submission, broker privacy and the OpenRouter image request. See the [editable architecture](../../system.excalidraw).
