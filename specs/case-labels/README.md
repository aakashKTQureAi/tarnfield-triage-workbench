# Reusable case labels

Confirmed by project owner · [PRD](../../PRD.md#overrides-and-curated-examples)

## User need

Staff need to describe cases consistently so authorized reviewers can find related examples later.

## Scope

Underwriting Assistants and standard, senior and CUO underwriters can create reusable labels and apply multiple existing or new labels to cases they are authorized to access.

## Behavior

Use Add existing label or Create label on the case. Store each addition as case metadata with label, case, actor and time. Append an audit event. Preserve all earlier labels, notes, evidence and review rows. Category updates preserve earlier attribution. Server authorization must enforce case scope.

## Acceptance criteria

- Repeat for an assistant, standard underwriter, senior and CUO. Create a label, reuse it on another authorized case and add a second label. Verify both labels and actors remain visible. Deny direct updates outside scope.
- Add a label after referral. Verify both reviewers’ original records stay unchanged. Reject any attempt to change a protected row through a label update.
- On an already captured case, verify an authorized admin can find the case by either label and date. An excluded case stays excluded. Labeling alone never captures, approves, selects or trains on a case.

## System impact

The shared panel supplies descriptive metadata to [dataset filtering](../review-dataset/README.md). Automatic capture reasons, training targets and permission to start training stay independent.

## Verification

Inspect the assistant, decision, release and escalation views for both controls. Check the admin filter against the examples above during implementation.

## Open questions and decisions

Maximum labels per case, team versus global reuse, and governance of the shared vocabulary remain open.

## Version 0 status

Staff can add reusable case metadata. Access tests verified both staff roles and broker isolation. See the [backend verification report](../version-zero/README.md).
