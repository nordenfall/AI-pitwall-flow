# HARNESS project settings

Shared by both clients. Read only the sections needed for the current task.
Main owns these settings. Keep paths and role names aligned with installed
instructions, wrappers, hooks and records. All paths are project-relative.

## Decision mode

`DECISION_MODE={{DECISION_MODE}}`

Use `key` for major choices or `guided` for learning. A task override expires
with the task. See the decision rules in `AGENTS.md`.

## Project

{{PROJECT_NAME}} · {{STACK}} ({{STACK_DECISION_ID}})
{{PROJECT_CONTEXT}}

## Checks

- Follow the scope rules in `AGENTS.md`. Run `./scripts/test.sh` for the full suite.
  For targeted runs, pass runner arguments. They replace the defaults.
- Lint — `./scripts/lint.sh`
- Index consistency — `python3 scripts/check_harness_indexes.py`
- Local environment — {{RUN_ENV}}
- Library documentation — {{DOCS_MCP}}
- For subagents, respect role-specific limits and tool permissions.
  Allowed — {{BASH_ALLOWED}}. Forbidden — {{BASH_FORBIDDEN}}.

## Records

- Goals and acceptance — `{{GOAL_FILE}}`
- Tasks — `{{TASKS_FILE}}` → `{{ACTIVE_SECTION}}`. Subtask example `{{SUBTASK_ID_EXAMPLE}}`.
  Open question marker `(? {{QUESTION_PREFIX}}<N>)`.
- Progress — `{{PROGRESS_FILE}}`. Pitfall index `{{PITFALLS_SECTION}}`.
- Decisions — `{{DECISIONS_FILE}}` → `{{INDEX_SECTION}}`. ID prefix `{{DECISION_PREFIX}}`.
- Task archive — `{{TASKS_ARCHIVE_FILE}}`
- Progress archive — `{{PROGRESS_ARCHIVE_FILE}}`. Full accounts under `{{PITFALLS_FULL_SECTION}}`.
- Decision archive — `{{DECISIONS_ARCHIVE_FILE}}`

## Roles

- Architecture and technical trade-offs — `{{DECIDER_AGENT}}`
- Implementer `{{EXECUTOR_1_NAME}}` — {{EXECUTOR_1_SCOPE}}
- Implementer `{{EXECUTOR_2_NAME}}` — {{EXECUTOR_2_SCOPE}}
- Focused checks — `verifier`
- Independent review and expert diagnosis — `reviewer`
- Report language — {{REPORT_LANG}}. Main records results in the conversation language.

## Routing

{{AGENT_ROUTING_TABLE}}

## References

{{REFERENCE_DOCS_TABLE}}
