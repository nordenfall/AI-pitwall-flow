---
name: project-memory
description: Maintain HARNESS decision and pitfall indexes, archive closed epics or reconcile project history. Skip routine progress entries and simple resume.
---

# Maintain project records

Main owns writes. Read Records and Checks in the project's `.harness/project.md`.
Identify sections by purpose in the file's own language. Preserve labels, IDs,
dates and existing history, including moved entries. Adapt new reports and
drafts to the conversation language unless explicitly overridden.

## Decisions and pitfalls

- Search the index before reading a record. Match decisions by ID or topic,
  pitfalls by symptom and the corresponding archive account by date and symptom.
- Create a decision's index row and body together. Use the configured prefix,
  unique ID and identical status in both places. Use `proposed`, `accepted`
  or `superseded by <replacement ID>`. On revision, assign a new ID and update
  the prior status in both places. Preserve the rationale. Archive the full
  decision under its ID before shortening it.
- Append a pitfall summary as `YYYY-MM-DD  lesson · symptom` and a full
  account starting with the same date in the configured archive section.
- Run the configured index check after changing either index or its records.
  Correct discrepancies against the original evidence.

## Close an epic

Before closing a code epic, require passing full-suite and lint results for
the final integrated code. Reuse valid results. Save grouped outcomes and
any unresolved manual checks. Move the expanded plan to the task
archive. Summarize the outcome in the backlog and keep outstanding manual
checks visible separately. Retain the active and most recently closed epic in
progress. Move earlier closed epic sections intact to the progress archive.

Create each archive only on its first entry. Give it a title in the conversation
language. Include the configured full pitfall heading exactly once in the
progress archive, even if the first entry is a closed epic. Give each archived
epic its own level-two heading. Verify moved records before removing originals.
