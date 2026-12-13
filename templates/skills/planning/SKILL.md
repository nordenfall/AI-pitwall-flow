---
name: planning
description: Plan an epic, dependency or shared contract. Consult on open architecture and technical choices, including those discovered during implementation.
---

# Plan the work

Main owns the plan and coordinates decisions. Look up Records and, when needed, Roles or
References in the project's `.harness/project.md`. For an epic, read the task
file header and start a progress section with the epic ID. Keep atomic tasks
intact. If all required decisions stand, proceed to technical decomposition.
For a single choice, use only the consultation rules below.

## Consult before committing to a choice

Apply the user's task override or the project `DECISION_MODE` in
`.harness/project.md` (default `key`). Check relevant accepted decisions.
Consult at design time and whenever new information changes the plan.

- `key` — ask about major architecture, stack, public behavior, data storage,
  security boundaries or hard-to-reverse commitments. Give a short comparison,
  recommendation and main cost. Resolve reversible local details within scope.
- `guided` — also discuss meaningful local choices before coding. Explain
  the problem, terms, viable alternatives, trade-offs and recommendation
  using one concrete input, code path and expected result. Cover failure
  behavior and how a test would demonstrate the difference. Group related
  choices into one checkpoint. Skip mechanical edits and settled conventions.

Use the read-only decider for unresolved comparisons that benefit from
analysis. Pass the mode, scope, constraints and criteria. Main must request
`xhigh` for a hard-to-reverse choice with conflicting constraints. Main can
explain a clear trade-off directly. The same approval rules apply either way.

Only Main asks the user. Wait for an explicit choice or delegation of that
specific decision before dependent edits or assignments. Silence, a proposed
record or an assumption never counts. Continue independent work only within
approved boundaries. If a premise changes, explain why and reopen only the
affected choice. Preserve pending questions and any task override in the
checkpoint across handoffs.

## Functional decomposition

1. Define observable behavior, acceptance criteria, dependencies and unknowns.
2. Link open questions to tasks with the configured marker. Remove the marker
   and question on resolution, log the answer and record lasting decisions.
   Keep proposals pending until resolved. Honor the scope of any delegation.

## Technical decomposition

In `guided`, group related files, tests and subtasks by independently testable
behavior. Each component must have one learning objective that fits one
walkthrough. Split unrelated concepts even when they share a feature.

For each ready component, specify its contract, owner, edit boundaries,
prerequisites, order, parallel work, acceptance criteria and check commands
in the active plan. Group baseline failures by cause. Each subtask should
fit one iteration and leave the repository usable.

Trace cross-module behavior from entry point to consumer. Name the modules
and expected consumer behavior in an integration check against final code.
Keep dependent work in one main session while a shared contract is open.
Record the condition for independent handoff. Link to decisions by ID.

## Guided epic approval

For `guided` epics only, write the plan in the active task section using the
guided template. Group subtasks under stable component IDs. Before coding,
Main must show the ordered components, learning objectives, grouped subtasks,
dependencies, checks and walkthrough stops in the main thread. Ask the user
to approve or adjust the breakdown.

Keep the plan `proposed`, save the pending checkpoint and end the turn.
Until explicit approval of this plan, limit work to research and planning.
Do not implement or assign any component. Answer questions,
revise and present changes as needed. Silence, a new session and approval
of a technology choice do not approve the plan.

Record `approved` on confirmation. Work on one component at a time. Wait for
explicit continuation after each walkthrough. On resume, check the
plan and checkpoint before coding. If component boundaries, order or learning
goals change materially, show the revised breakdown and obtain fresh approval
before proceeding. Preserve completed IDs. Skip reapproval for routine edits.
