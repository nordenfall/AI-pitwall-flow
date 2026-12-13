# {{PROJECT_NAME}}

Stack — {{STACK}}.

{{PROJECT_CONTEXT}}

Use Russian for replies and project records unless requested otherwise.

## Start or resume

Read `{{PLAN_FILE}}` and `{{DECISIONS_FILE}}` in full instead of replaying chat.
Resume from «Дальше» at `[>]` using the recorded baseline.
For a new task, run `{{TEST_COMMAND}}` first. Record the baseline in the checklist.
Create a subtask per relevant failure or related group.

- For an untested feature, write a covering test first.
- Fix code when a test fails. Leave the test intact. Investigate a suspect test
  separately using evidence of intended behavior. Report doubt under «Требует решения».
- On each completed subtask mark `[x]` and immediately append a fact to
  `{{LOG_SECTION}}` in the plan.
- Done requires all tests, including new ones, passing via `{{TEST_COMMAND}}`
  without arguments, then a passing `{{LINT_COMMAND}}`.

Search before reading ranges. Redirect long logs to files and read relevant
parts. Before switching sessions update `[>]` and log facts in `{{LOG_SECTION}}`.
Record non-obvious rationale in decisions. Use short references in code.
Avoid comments restating code.

## Delegation

Handle one or two clear edits yourself. Otherwise give `{{AGENT_NAME}}` the task,
boundaries and check command. The agent reads the plan and decisions directly
and cannot edit state. Require four sections — Сделано (`файл:строка`),
Допущения, Требует решения, Команда проверки. Use the first for the log.

{{MCP_NOTE}}
