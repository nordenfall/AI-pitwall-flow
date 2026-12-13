# {{PROJECT_NAME}}

Stack ({{STACK_DECISION_ID}}) — {{STACK}}.
Use `./scripts/test.sh` and `./scripts/lint.sh`.
{{MCP_NOTE}}

Reply and maintain project records in Russian unless requested otherwise.
Keep field names and follow each file's header.

## Context

- For a standalone request, start with relevant code and checks.
- Resume at `[>]` in `{{TASKS_FILE}}` → `{{ACTIVE_SECTION}}` using «Сделано»
  and «Дальше». Otherwise find unfinished items in the active epic.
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
Stay in session while context helps. Update «Сделано» and «Дальше» at `[>]`
before pausing, handing off or restarting after a task, client or context change.

Explain why in at most {{COMMENT_MAX_LINES}} comment lines. Put detailed rationale in decisions.
