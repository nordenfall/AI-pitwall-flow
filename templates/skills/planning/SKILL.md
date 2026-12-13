---
name: planning
description: Plan a HARNESS epic or a change with dependencies, open technology choices or cross-module contracts. Skip for a small self-contained edit.
---

# Plan the work

Main owns the plan and decisions. Look up Records and, when needed, Roles or
References in the project's `.harness/project.md`. For an epic, read the task
file header and start a progress section with the epic ID. Keep atomic tasks
intact. If all required decisions stand, proceed to technical decomposition.

## Functional decomposition

1. Define observable behavior, acceptance criteria, dependencies and unknowns.
   Check the decision index by topic or ID and read only relevant decisions.
2. Ask the configured decider to compare options only for unresolved technology
   choices. Give constraints and criteria. Before calling the decider, Main
   must request `xhigh` for this assignment if the choice is hard to reverse
   and conflicting constraints force a trade-off. Otherwise keep the default.
   A `proposed` choice remains pending.
   Continue independent work without assuming approval.
3. Mark material questions with the configured question marker and link each to
   its task. Ask when an answer matters or record a reversible assumption at
   the checkpoint. On resolution, remove the marker and question, log the
   answer and record any non-obvious decision.

## Technical decomposition

For each ready component, specify its contract, owner, edit boundaries,
prerequisites, order, parallel work, acceptance criteria and check commands
in the active plan. Group baseline failures by cause. Each subtask should
fit one iteration and leave the repository usable.

Trace cross-module behavior from entry point to consumer. Name the modules
and expected consumer behavior in an integration check against final code.
Keep dependent work in one main session while a shared contract is open.
Record the condition for independent handoff. Link to decisions by ID.
