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

## Required skill triggers

At each stage, Main must load and follow every matching skill before the
listed action. Skip unrelated skills. Recheck triggers when scope, risk or
evidence changes. A description alone is insufficient. Reuse instructions
only while current and available in context. Subagents follow their own
role instructions and permissions.

| Skill | Trigger | Load before |
| --- | --- | --- |
| `planning` | An epic, open technology choice, task dependency or cross-module contract | Starting the epic, decomposing work, choosing technology or defining contracts |
| `delegation` | Work goes to an implementer or an independent explorer | Drafting the assignment or allocating files, even for one agent |
| `verification` | Explicit review request, complex evidence, integration risk, specific doubt or high impact | Assessing evidence, choosing a review route or starting a review |
| `debugging` | An unexplained or intermittent failure, conflicting evidence or competing causes | Investigating the cause at any stage, including before an expert escalation |
| `project-memory` | Decision or pitfall changes, index maintenance, history reconciliation, archiving or epic closure | Editing the records, moving entries or closing the epic |
| `add-subagent` | The user requests a persistent role | Designing, creating or porting the role. Copy the Indexed records rule into its prompt |

Routine progress, checkpoint updates and index lookups alone skip `project-memory`.
Basic checks still apply to small edits. Skill loading never implies delegation.
Read only relevant sections of `.harness/project.md` for local settings.
If invocation is unavailable, read the installed `SKILL.md` under
`.agents/skills/<name>/` (Codex) or `.claude/skills/<name>/` (Claude Code).
If missing, report the gap and continue independent work.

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
