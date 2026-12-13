# {{PROJECT_NAME}}

Stack ({{STACK_DECISION_ID}}) — {{STACK}}.
{{PROJECT_CONTEXT}}

{{MCP_NOTE}}

Main owns integration, acceptance and project records. Respect user model and
effort choices. Use the user's current conversation language for replies and
new project prose unless explicitly overridden. Pass that language to each agent.
Preserve history, labels, headings, IDs and status tokens. Keep internal
instructions in English.

## Work and context

Handle small, self-contained changes directly. Skip epic planning and delegation
when scope is clear. Answer questions directly. Search before reading ranges.
Redirect long output to files. For requirements consult `{{GOAL_FILE}}`.
Resume at `[>]` in `{{TASKS_FILE}}` → `{{ACTIVE_SECTION}}` or find unfinished
active items. Read only relevant facts in `{{PROGRESS_FILE}}`.

## Skills on demand

Read only the relevant sections of `.harness/project.md` for local settings
and references. Use each skill only when its trigger applies.

- `planning` — decompose an epic, resolve open choices or plan shared contracts.
- `delegation` — assign independent work and coordinate file ownership.
- `verification` — assess complex evidence, specific doubts or high-impact changes.
- `debugging` — isolate unexplained failures or conflicting evidence.
- `project-memory` — maintain indexes, archive records or close an epic.
- `add-subagent` — create a persistent role. Copy the Indexed records rule.

## Indexed records

When consulting indexed records, search the index first. Find decisions by ID
or topic in `{{DECISIONS_FILE}}` → `{{INDEX_SECTION}}` and pitfalls by symptom in
`{{PROGRESS_FILE}}` → `{{PITFALLS_SECTION}}`. Read only matching decisions by ID
or archive entries by date and symptom. Read a whole indexed file only when
the task explicitly requires it.

## Checks and progress

Run `./scripts/test.sh` before edits on new code tasks. Log and share the baseline
once. Reuse it only while applicable. For uncovered behavior, write a failing
test first. Investigate suspect tests separately. Never weaken tests to pass.
Before accepting code, run `./scripts/test.sh` without arguments, then `./scripts/lint.sh`.
Both must pass. Report failures and skipped checks. For prose alone, verify
content and links.
Choose review by risk even for a one-line change. Accept verified low-risk
changes directly. Disclose missing independent review.

Mark completed subtasks `[x]` and immediately log outcomes, paths and checks
under their epic or general updates for standalone work. Before a pause or
handoff, create or update the `[>]` checkpoint with completed work and next step.
Preserve unrelated checkpoints. Limit rationale comments to {{COMMENT_MAX_LINES}} lines.
Put detailed rationale in decisions.
