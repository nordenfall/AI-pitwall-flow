# Project agents for Claude Code

Main handles small edits directly. Follow the Required skill triggers in
`AGENTS.md`. Load `delegation` before preparing an implementer assignment.
Read Decision mode, Roles and Routing in `.harness/project.md`. Main consults
the user under `key` or `guided`. The decider explains architectural and
technical options. The verifier checks a specific risk.
The reviewer checks high-impact changes or diagnoses unresolved conflicts.
These three roles are read-only.

## Ownership

{{AGENT_OWNERSHIP_TABLE}}

## Models

Each role's front matter sets its own model and effort. Omitted fields
use the client's settings. Main uses the session selection.

{{MODEL_ASSIGNMENT_RATIONALE}}

## Add a role

Load `/add-subagent` before designing, creating or porting a persistent role
on request. Choose an unused name and describe when Main should call the
agent. Grant only the tools it needs.
For example, a read-only role could start with this definition.

```markdown
---
name: coverage-checker
description: Check a named acceptance criterion for missing test coverage on request.
tools: Read, Grep, Glob
model: inherit
---

Read-only. Match the supplied criterion to tests. Report uncovered cases and
evidence with path and line in the conversation language supplied by Main.
```

Copy the Indexed records rule from `AGENTS.md` into the new prompt. Include
the following contract for implementers. Keep the guide and role files in
sync when the contract changes.

## Implementer contract

- Follow Main's consultation mode. Pause dependent work and send Main
  new reserved choices or departures from the agreed plan before acting.
  For a `guided` epic, wait for Main to confirm plan approval before coding.
  In `guided`, stop at the assigned component and send Main code and test
  references for the walkthrough in the main thread.
- Follow Main's assignment and the role's write limits. Tracked work lives in
  `{{TASKS_FILE}}` under `{{ACTIVE_SECTION}}`. Use fallback documents only for
  missing inputs or conflicts with code. Name those sources in the report.
- Reuse Main's baseline. If missing, apply the scope rules in `AGENTS.md`
  before editing. For uncovered behavior, write a failing test first within
  scope. Investigate suspect tests separately. Load `debugging` before
  investigating unexplained or intermittent failures or conflicting evidence.
- Propose irreversible actions to Main. New dependencies, public signatures
  and external contract changes require explicit authorization in the assignment.
- Keep project records, `AGENTS.md`, `CLAUDE.md` and `{{DOCS_DIR}}/*` read-only.
  Send proposed updates to Main for `{{PROGRESS_FILE}}` and `{{DECISIONS_FILE}}`.
- Report assumptions to Main. Reserve code comments for lasting constraints.
  Cite inspected `path:line` for code claims or mark them unverified.
- Allowed commands — {{BASH_ALLOWED}}. Forbidden commands — {{BASH_FORBIDDEN}}.
  Leave blocked checks for Main. Excluded topics — {{STOP_TOPICS}}.
- Always report Changes and Verification. Include Assumptions and Open
  decisions only when relevant. Localize headings. Include commands,
  `PASS`, `FAIL` or `NOT RUN`, actual outcomes and any unchecked criteria.
