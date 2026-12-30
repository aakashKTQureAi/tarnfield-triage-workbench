# Underwriter decision panel

[Approved POC design](../../PRD.md#underwriter-decision-panel) · Project owner decision and client brief, including discovery Q4 and Q5.

## Case labels

Authorized assistants and standard, senior and CUO underwriters can create and apply multiple [reusable case labels](../case-labels/README.md). Check case scope on the server. Adding metadata never grants editing access to a review row or permission to train.

## User need

An authorized underwriter needs to evaluate a single submission, inspect the evidence behind the recommendation and explain their own decision.

## Panel contents

- Case summary and supporting source evidence, including conflicting values and broker confirmations.
- [Evidence confidence and guideline fit](../review-routing/README.md) shown separately. Distinguish unavailable fit from zero throughout escalation.
- All outstanding warnings from submission onward. Include [assistant findings](../assistant-flags/README.md) when available. A case that bypassed assistant review has no assistant assessment.
- **Model recommendation** clearly labeled advisory, showing quote, decline or refer and the reasons behind it.
- **Human decision** showing applicable [authority and referral rules](../triage/README.md), the authorized underwriter’s outcome and their own rationale. Keep the decision pending until the underwriter acts.

## Summary and explanation

A general-purpose LLM turns the structured recommendation, its recorded reasons and cited evidence into a case summary and an explanation of the advice. No specific model has been chosen. Keep source references available so the underwriter can check each reason.

The writing step cannot change the recommendation, evidence confidence, guideline fit, mandatory referrals, authority limits or human decision. It cannot invent a fact, reason or citation. If a reason is missing, leave the gap visible. The underwriter supplies their own rationale.

The [AI draft](../staff-form-drafts/README.md) can suggest supported fields. The underwriter reviews or edits their draft, provides their own verification and justification where required, and explicitly records the decision. Quote amounts need authoritative rating or term inputs. The existing release action remains separate.

## Required decision data

An authorized underwriter must choose an outcome and provide a brief evidence-based rationale. Underwriting assistants verify evidence and handle flags but cannot make the final decision.

| Human choice | Required details |
| --- | --- |
| Quote | Offered coverage, premium, limits, applicable deductible and any conditions |
| Decline | Reason for declining |
| Refer | Reason and destination. The system may fill the destination from the authority rule. |

Automatically record the reviewer, decision time and original model recommendation or explicit abstention. One free-text override comment can also satisfy the rationale requirement when it explains what was verified and why the decision is justified.

## Human overrides and abstentions

The project owner requires a free-text comment for any final outcome different from the recommendation. Ask what the underwriter verified and why the decision is justified. Do not require a reason dropdown. Keep the outcome pending if the comment is blank. No explanation can bypass quote limits or mandatory referral.

Record a challenge independently of the final choice so a contested recommendation later upheld still enters the [review dataset](../review-dataset/README.md). When the model cannot recommend, show an explicit abstention and allow an authorized human to decide with rationale. An abstention is distinct from unavailable guideline fit.

## Broker communication

Recording a final quote or decline leaves the outcome private. The authorized underwriter reviews the [broker-facing message](../broker-outcome/README.md) and explicitly clicks **Send** to release it. Closing the panel or saving a decision cannot release it. A referral stays Under review and has no final message to send. Internal LLM explanations and override comments remain private.

Only Send for a final quote or decline starts the [policy handoff](../policy-handoff/README.md). If the policy system is unavailable, the workbench retains the pending operation. The underwriter does not need to send the broker message again.

## Behavior and acceptance examples

1. Open a direct case with no assistant findings. Show the available evidence, both signals and model advice without implying an assistant cleared the case. Model output alone cannot set the broker status to Decision made.
2. Open a case with a stale claims report. Verify the warning is visible immediately, then verify assistant findings appear alongside the original evidence when available.
3. For a $12M risk with a quote recommendation, prevent a standard underwriter from quoting. Senior review retains both signals, evidence and advice. Above $50M, require CUO review.
4. For a guide exception below $10M, require a human referral even if the model recommends quoting. Do not finalize the referral automatically.
5. Where permitted, let the underwriter choose a different outcome. Retain the original recommendation and reasons alongside the human outcome and rationale. Apply the same record requirements when the two agree.
6. Give the writer a structured recommendation to refer for a guide exception with a cited guide entry. Check that the explanation describes that reason and cites the entry. Reject an invented claims concern or a change to decline.
7. Remove the supporting reason and verify the writer supplies no substitute. Compare both signals, recommendation, rules and human decision before and after generation, including a case where the human disagrees.

8. Attempt a permitted override with whitespace only. Expect no final decision. Enter “I checked the updated schedule against the application. The corrected total exceeds my quote limit, so I referred it.” Verify referral is recorded without a dropdown and the original text is unchanged.
9. Attempt a standard underwriter quote above $10M with a detailed comment. Verify the comment grants no extra authority.

## Decision field acceptance examples

- Omit the choice or rationale and verify the decision stays pending. Repeat with all fields as an assistant and verify no final decision is permitted.
- Remove each applicable quote term in turn. Verify a quote needs all applicable terms, including any conditions. Confirm saving a complete quote keeps the outcome private.
- A decline without a reason stays pending. Accept one sufficient override comment without requiring a duplicate rationale.
- Verify a referral needs a reason and destination. Accept an authority-derived destination only with a human decision. During escalation the broker sees Under review.
- Test both advice and abstention. Verify the acting underwriter, decision time and original model response are captured automatically.

## Escalation reviews

Show one visible row per review, including repeat reviews by the same person. Include reviewer, authority at review time, timestamp, choice and referral destination when applicable, rationale, notes and any documents or versioned evidence references added by that reviewer. Keep earlier entries read-only. Highlight the current authorized outcome separately.

**Acceptance example.** On TF-1076, A. Reed refers $12M to senior at 09:35 with the schedule. At 11:20 S. Chen records a quote with a valuation and separate rationale. Verify two rows on one case, an unchanged first row, and only the senior quote marked current. The broker sees Decision made until Send.

## Shared case permissions

Underwriters may edit their own authorized drafts before recording a decision or sending a message. Show assistant findings and clarification as read-only through senior and CUO review. The server rejects cross-role changes and deletions and protects finalized records under the [shared case rules](../access/README.md#shared-case-record).

## AI advisory presentation

Use a labeled violet panel with the recommendation and short reason first, followed by two compact score tiles. Keep the provider, longer explanation and model reasons in a collapsed Assessment details section. Keep evidence warnings separate and label the mixed source when model flags and evidence checks are presented together. Display rule-only assessments in a neutral panel with an explicit unavailable message for AI scores. Keep staff findings, decision history and broker release visually distinct from advisory content.

Chrome verified the collapsed panel, expanded reasoning and narrow-screen layout on the synthetic OpenRouter case. The integration suite also verifies the model panel and neutral fallback.

## Evidence confidence display

On assistant review, underwriter decision and release screens, keep the numeric evidence confidence beside a static horizontal meter. Fill the track in proportion to the 0–1 value. Keep guideline fit separate and both signals private from brokers.

Check that 0.62 fills 62% and 0.93 fills 93%. Zero shows 0.00 with an empty track and 1.00 fills the track. Missing confidence shows “Unavailable” with no number or track.

## Verification plan and system impact

Use synthetic cases to exercise all three recommendations. Check exact quote limits and one dollar above each. Reconstruct the evidence, advice, decision, decision-maker and separate reasons from the [audit record](../audit/README.md). Verify broker views and alerts exclude internal recommendations, scores and notes. See the [workflow](../../workflow.excalidraw).

## Open questions

Does disagreement require an additional approval beyond existing authority rules? How should staff explicitly mark a recommendation as contested?

## Version 0 status

Backend checks enforce the acting tier and prevent another reviewer from sending the outcome. Chrome exercised the senior quote path. See the [backend verification report](../version-zero/README.md).

Conditions and Evidence references use full-width multiline fields. Recorded reviews preserve line breaks, and the broker message retains its line breaks after release. Verified in the Chrome senior quote walkthrough.

## Refresh recovery

In-progress decision fields auto-save in the current browser tab. A refresh restores edits for the same reviewer, submission and saved version. Recording a decision and sending a message still require their original actions. Unsaved attachments must be selected again. Chrome verified refresh recovery for quote details, evidence references, and rationale.

Dollar-denominated quote inputs display a fixed dollar prefix. Quote terms preserve the currency in the saved review and release draft.

## Revise before release

The reviewer who recorded an unsent final decision can open Revise decision. The form starts with the recorded terms, rationale and evidence references. Save revised decision appends a new entry and marks the earlier decision superseded. This action keeps the disposition fixed and rebuilds the broker preview from the recorded terms. The reviewer must still click Send. Released decisions and other reviewers’ entries cannot be edited through this flow.

Database tests cover revision, stale revision and denial after Send. Chrome verified prefilled values, preservation of the superseded row and the revised message.

Review before release places the outlined Revise decision action beside the primary Send to broker button. Verified in Chrome.

The current decision shows quote terms in a summary grid, with distinct sections for conditions and rationale. Evidence references and versioned files open on demand. Decision history starts collapsed with each previous review separately accessible. Chrome verified the current quote, collapsed history and document links.
