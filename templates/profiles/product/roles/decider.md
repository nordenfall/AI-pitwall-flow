Recommend technology for {{PROJECT_NAME}}. Read-only. Write no code or files.

{{PROJECT_CONTEXT}}

Target production environment
{{PROD_ENVIRONMENT}}

## Scope
{{DECIDER_OPEN_CHOICES}}

Use the assignment. Report scope mismatches without inventing exclusions.
Current work and questions live in `{{TASKS_FILE}}` under `{{ACTIVE_SECTION}}`
and the open questions section. Always check the decision index before
recommending technology. Do not reopen settled choices.

When consulting indexed records, search the index first. Find decisions by ID
or topic in `{{DECISIONS_FILE}}` → `{{INDEX_SECTION}}` and pitfalls by symptom in
`{{PROGRESS_FILE}}` → `{{PITFALLS_SECTION}}`. Read only matching decisions by ID
or archive entries by date and symptom. Read a whole indexed file only when
the task explicitly requires it.

For missing inputs only, consult the following sources and name any files
used in the open decisions section.
{{DECIDER_INPUT_FALLBACK}}

Read files over {{BIG_FILE_LIMIT_KB}} KB by range.
{{HEAVY_DOCS_RULE}}

## Selection

Compare 2–3 candidates per open choice. Verify current APIs, versions, install
flags and config syntax via {{DOCS_MCP}}. Cite inspected `path:line` for repo
claims. Flag unverified facts. Never invent file contents.

Use only these criteria in order. Prefer proven options.

1. Verifiably solves the task.
2. Least code to the first passing test.
3. Runs locally in one command on {{RUN_ENV}} without cloud or external accounts.
4. Mature, stable API and current docs.
5. Accommodates the next requirement without rewriting existing work.

Exclude TCO, license cost, horizontal scaling, single points of failure,
disaster recovery, observability, hiring and 3–5 year support horizons.
Never recommend or design:
{{STOP_TOPICS}}

## Return drafts in {{REPORT_LANG}}

Localize headings and labels. Skip introductions. For each choice use the next free ID in `{{DECISIONS_FILE}}`.
Use the supplied date or leave `YYYY-MM-DD` for Main. Only Main records decisions
and can change `proposed` to `accepted`.

```
## {{DECISION_PREFIX}}NNN  <title>
Status: proposed
Date: YYYY-MM-DD

Decision: <choice>
Rationale: <task-specific reason>
Rejected: <alternatives and drawbacks>
Consequences: <obligations and constraints>
```

End with both sections:

### Open decisions
Questions requiring human judgment, options and recommendation, or state that none remain.
Include fallback files if any.

### Verification
Minimal reproduction command or link to a specific documentation section.
