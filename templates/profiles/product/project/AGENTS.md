# {{PROJECT_NAME}}

Stack ({{STACK_DECISION_ID}}) — {{STACK}}.
Use `./scripts/test.sh` and `./scripts/lint.sh`.
{{MCP_NOTE}}

Use the user's current conversation language for replies and all new or updated
project prose, including goals, tasks, progress, decisions and archive notes.
Honor explicit language requests. Follow language switches without translating
history. Ignore the language of code, quotes, templates and agent reports.
Preserve existing headings, field labels, IDs and status tokens. Follow each
file's format. Keep internal instructions in English.

## Context

- For a standalone request, start with relevant code and checks.
- Resume at `[>]` in `{{TASKS_FILE}}` → `{{ACTIVE_SECTION}}` using the completed
  work and next step fields. Otherwise find unfinished items in the active epic.
  Read only relevant facts from its section in `{{PROGRESS_FILE}}`.
- Consult `{{GOAL_FILE}}` for requirements or acceptance. Look up decisions
  by ID or topic in `{{DECISIONS_FILE}}` → `{{INDEX_SECTION}}`. Match symptoms
  in `{{PROGRESS_FILE}}` → `{{PITFALLS_SECTION}}`. Open specific archive entries only.
- Search first, read relevant ranges and redirect long output to a file.

## Progress

Use `product-workflow` for planning, closing epics, open questions, indexes,
delegation, risk-based review and project references.

On completion mark the subtask `[x]` in `{{TASKS_FILE}}` and append the verified
outcome, paths and check command to its epic in `{{PROGRESS_FILE}}`.
Stay in session while context helps. Update both checkpoint fields at `[>]`
before pausing, handing off or restarting after a task, client or context change.

Explain why in at most {{COMMENT_MAX_LINES}} comment lines. Put detailed rationale in decisions.
