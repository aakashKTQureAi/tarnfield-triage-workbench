# <Feature name>

Copy this file to `specs/<feature-slug>/README.md` and remove this line.

**Status** — Proposed
**Source** — <Discussion or brief reference>
**PRD** — [Scope and success criteria](../../PRD.md#scope-and-success-criteria)

## User need

Who is doing what, what gets in their way, and what should change?

## Scope

Describe the smallest useful behavior and explicit exclusions.

## Behavior

Describe the trigger, inputs, steps, expected result and relevant failure cases.

## Acceptance criteria

- Given <starting state>, when <action>, then <observable result>.

## System impact

Identify affected components, data and dependencies. Update the [diagram](../../system.excalidraw) when confirmed.

## Verification

For each runnable step, record the following before moving on.

- State the smallest behavior to verify and list the main functions and helpers involved.
- Map each function to unit tests for expected behavior, boundaries and relevant failures.
- Give setup, run and test commands, sample inputs, expected output and actual results.
- Record the backend walkthrough, diagram impact and any limitations.
- Mark owner verification pending until the owner runs the step and explicitly confirms.

## Open questions and decisions

List unresolved questions separately from dated decisions and their sources.
