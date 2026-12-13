# {{PROJECT_NAME}}

Stack ({{STACK_DECISION_ID}}) — {{STACK}}.
{{PROJECT_CONTEXT}}

{{MCP_NOTE}}

Use the user's current conversation language for replies and all new or updated
project prose, including goals, tasks, progress, decisions and archive notes.
Honor explicit language requests. Follow language switches without translating
history. Ignore the language of code, quotes, templates and agent reports.
Preserve existing headings, field labels, IDs and status tokens. Follow each
file's format. Keep internal instructions in English.

## Context

- Handle small, self-contained changes directly. Start with relevant code and
  checks. Skip epic planning and delegation when the outcome and scope are clear.
  Choose review by risk even for a one-line change.
- Resume at `[>]` in `{{TASKS_FILE}}` → `{{ACTIVE_SECTION}}` using the completed
  work and next step fields. Otherwise find unfinished items in the active epic.
  Read only relevant facts from its section in `{{PROGRESS_FILE}}`.
- Consult `{{GOAL_FILE}}` for requirements or acceptance.
- Search first, read relevant ranges and redirect long output to a file.
- When creating a new agent, copy the Indexed records rule into its instructions.

## Indexed records

When consulting indexed records, search the index first. Find decisions by ID
or topic in `{{DECISIONS_FILE}}` → `{{INDEX_SECTION}}` and pitfalls by symptom in
`{{PROGRESS_FILE}}` → `{{PITFALLS_SECTION}}`. Read only matching decisions by ID
or archive entries by date and symptom. Read a whole indexed file only when
the task explicitly requires it.

## Checks

For a new code task, run `./scripts/test.sh` before edits. Record the baseline
once and share it with implementers. Reuse it on resume if still applicable.
Group related failures, distinguish existing failures and stay within scope.
For uncovered behavior, write a failing test first. Fix the implementation
without weakening tests. Investigate a suspect test separately against the
intended behavior and report unresolved doubts.

Before accepting code, run `./scripts/test.sh` without arguments, then
`./scripts/lint.sh`. Both must pass. Report failures and skipped checks.
For prose-only changes, verify the affected content and links.

## Progress

Use `product-workflow` for planning, closing epics, open questions, indexes,
delegation, risk-based review and project references.

For tracked work, mark the subtask `[x]` in `{{TASKS_FILE}}` and immediately
append the verified outcome, paths and check command to its epic in
`{{PROGRESS_FILE}}`. For standalone changes, record a short result in the
general updates section without creating an epic. Answer questions directly.
Stay in session while context helps. Before pausing or handing off unfinished
work, create or update its `[>]` checkpoint with completed work and next step.
Preserve unrelated checkpoints.

Explain why in at most {{COMMENT_MAX_LINES}} comment lines. Put detailed rationale in decisions.
