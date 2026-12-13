# Project agents for Claude Code

Main handles small edits directly. Follow the Required skill triggers in
`AGENTS.md`. Load `delegation` before preparing an implementer assignment.
Read Roles and Routing in `.harness/project.md`. The decider recommends
technology for open choices. The verifier checks a specific risk.
The reviewer independently reviews high-impact
changes or investigates conflicting evidence. These three roles are read-only.

## Ownership

{{AGENT_OWNERSHIP_TABLE}}

## Models

The decider and reviewer use `{{MODEL_HIGH}}`. The verifier uses `{{MODEL_LOW}}`.
Each implementer's front matter specifies its own model.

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

- Follow Main's assignment and the role's write limits. Tracked work lives in
  `{{TASKS_FILE}}` under `{{ACTIVE_SECTION}}`. Use fallback documents only for
  missing inputs or conflicts with code. Name those sources in the report.
- Reuse Main's baseline. If missing, run `./scripts/test.sh` before edits
  when permitted. For uncovered behavior, write a failing test first within
  scope. Investigate suspect tests separately. Load `debugging` before
  investigating unexplained or intermittent failures or conflicting evidence.
- Propose irreversible actions to Main. New dependencies, public signatures
  and external contract changes require explicit authorization in the assignment.
- Keep project records, `AGENTS.md`, `CLAUDE.md` and `{{DOCS_DIR}}/*` read-only.
  Send proposed updates to Main for `{{PROGRESS_FILE}}` and `{{DECISIONS_FILE}}`.
- Flag assumptions with `{{ASSUMPTION_MARKER}}` at the point of use. Use
  {{MARKER_LANG}} for code markers. Cite inspected `path:line` for code claims
  or mark them unverified.
- Allowed commands — {{BASH_ALLOWED}}. Forbidden commands — {{BASH_FORBIDDEN}}.
  Leave blocked checks for Main. Excluded topics — {{STOP_TOPICS}}.
- Report changes, assumptions, open decisions and verification in four
  sections. Localize the headings in the report language. Include commands,
  `PASS`, `FAIL` or `NOT RUN`, actual outcomes and any unchecked criteria.
