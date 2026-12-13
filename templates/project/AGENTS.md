# {{PROJECT_NAME}}

Stack ({{STACK_DECISION_ID}}) — {{STACK}}.
{{PROJECT_CONTEXT}}

{{MCP_NOTE}}

Main owns integration, acceptance and records. Unless overridden, use the
current conversation language for replies and new project prose. Pass that language to each agent.
Preserve history, labels, headings, IDs and status tokens. Write internal instructions in English.

## Work and context

Answer directly. Handle small, self-contained edits yourself. Skip epic planning
and delegation for them. Search before reading ranges. Redirect long output to files.
Check requirements in `{{GOAL_FILE}}`. Resume at `[>]` or unfinished work in
`{{TASKS_FILE}}` → `{{ACTIVE_SECTION}}`. Read only relevant `{{PROGRESS_FILE}}` entries.

## Decision mode

Before design or edits, Main checks `DECISION_MODE` in `.harness/project.md`
(`key` if absent). Honor task overrides through handoff. Only change the
project setting on request. Pass the mode and agreed boundaries to agents.

- `key` — ask about major architecture, stack, public contracts, storage,
  permissions or costly commitments. Resolve reversible local details and
  briefly summarize the important choices and trade-offs.
- `guided` — also agree on meaningful implementation choices, including
  algorithms, data flow, error handling and tests. Work one component at a time.

For choices covered by the mode, Main must get explicit approval or delegated
authority for that choice before dependent edits or assignments, even when
working alone. Group related questions. Continue independent work. If assumptions
change mid-task, reopen affected choices first. Check the diff against agreements.
Follow settled decisions and routine conventions without asking again.

## Guided walkthroughs

For `guided` epics only, group subtasks in `{{TASKS_FILE}}` by component
(one behavior, one learning objective). Show the ordered plan and walkthrough
stops in the main thread. Wait for explicit user approval before implementing
or assigning any component, including independent work. Check approval on
resume. Follow `planning` for revisions.

In `guided` only, after each verified component (one coherent behavior),
Main must explain it in the main thread, even for solo work. Trace an example
through the actual code and test with `path:line` references. Explain why the
approach fits, what the check showed and any limitations. Invite questions.

If work remains, save a `[>]` checkpoint awaiting continuation and end the turn.
Wait for the user's explicit go-ahead before starting or assigning the next
component, even after resuming. Silence and questions do not count. Answer
in the same thread and stay paused. Walk through the final component too.

## Required skill triggers

Main must load and follow each matching skill before acting. Skip others.
Reassess when scope, risk or evidence changes. Descriptions alone are insufficient.
Reuse current instructions in context. Subagents follow their role limits.

| Skill | Trigger | Load before |
| --- | --- | --- |
| `planning` | Epic, choice requiring consultation, task dependency or shared contract | Starting the epic, decomposing, choosing or defining contracts |
| `delegation` | Even one implementer or independent explorer | Drafting assignments or allocating files |
| `verification` | Review request, complex evidence, integration risk, doubt or high impact | Assessing evidence or routing review |
| `debugging` | Unexplained or intermittent failure, conflicting evidence or competing causes | Investigation or expert escalation |
| `project-memory` | Decision, pitfall, index or history changes, archiving or epic closure | Editing records or closing the epic |
| `add-subagent` | Requested persistent role | Designing, creating or porting it. Copy the Indexed records rule |

Routine progress, checkpoints and index lookups skip `project-memory`.
Skills never imply delegation. Consult relevant `.harness/project.md` sections.
If skill invocation is unavailable, read `<name>/SKILL.md` under `.agents/skills/` (Codex)
or `.claude/skills/` (Claude Code). Report missing skills and continue independent work.

## Subagent effort

Respect user model and effort choices. Before each call, apply the skill's
criteria to the role default. Escalation levels are minimums. Size or retry count
alone never warrants escalation. Override only for this assignment. Preserve
session and saved settings. If unsupported, keep the default and report the limit.
Log escalations in `{{PROGRESS_FILE}}` with role, reason, requested level and
whether confirmed.

## Indexed records

When consulting indexed records, search the index first. Find decisions by ID
or topic in `{{DECISIONS_FILE}}` → `{{INDEX_SECTION}}` and pitfalls by symptom in
`{{PROGRESS_FILE}}` → `{{PITFALLS_SECTION}}`. Read only matching decisions by ID
or archive entries by date and symptom. Read a whole indexed file only when
the task explicitly requires it.

## Checks and progress

Run `./scripts/test.sh` without arguments for the full suite or pass
selectors for targeted tests. Share the baseline before edits. Combine
applicable checks and expand coverage if scope grows.

- Prose only — verify content and links.
- Local, low risk — targeted tests before and after.
- Cross-module — affected tests first, then full suite and consumer scenario.
- Critical or uncertain changes (impact or coverage unclear) — full suite before and after.
  Treat permissions, payments and irreversible migrations as critical.
- Epic closure involving code — full suite on the integrated result.

Require `./scripts/lint.sh` after code changes and at code epic closure.
Reuse results only for unchanged inputs and conditions.
For uncovered behavior write a failing test first. Investigate suspect tests
separately. Never weaken tests. Report failures and skips. Require passing checks.
Choose review by risk regardless of size. Accept verified low-risk work directly.
Disclose missing required review.

Mark finished items `[x]`. Group related steps in one entry per outcome
with paths and checks under the epic or general updates. Before pausing or
handing off unfinished work, save progress and update `[>]` with completed
work and next step. Preserve unrelated checkpoints. Limit rationale comments
to {{COMMENT_MAX_LINES}} lines. Keep detailed rationale in decisions.
