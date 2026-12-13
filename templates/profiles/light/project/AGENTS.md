# {{PROJECT_NAME}}

Stack — {{STACK}}.

{{PROJECT_CONTEXT}}

Use the user's current conversation language for replies and all new or updated
project prose, including the plan, checklist, log and decisions. Honor explicit
language requests. Follow language switches without translating history.
Ignore the language of code, quotes, templates and agent reports. Preserve
existing headings, field labels, IDs and status tokens. Keep internal instructions
in English.

## Start or resume

Read `{{PLAN_FILE}}` and `{{DECISIONS_FILE}}` in full instead of replaying chat.
Resume from the next step at `[>]` using the recorded baseline.
For a new task, run `{{TEST_COMMAND}}` first. Record the baseline in the checklist.
Create a subtask per relevant failure or related group.

- For an untested feature, write a covering test first.
- Fix code when a test fails. Leave the test intact. Investigate a suspect test
  separately using evidence of intended behavior. Report doubts as open decisions.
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
boundaries, conversation language and check command. The agent reads the plan
and decisions directly and cannot edit state. Require changes (`path:line`),
assumptions, open decisions and a check command. Summarize changes in the log
in the conversation language even if the report uses a different language.

{{MCP_NOTE}}
