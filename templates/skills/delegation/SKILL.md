---
name: delegation
description: Prepare and coordinate HARNESS assignments when Main needs an implementer or independent exploration. Use for parallel file ownership and handoffs.
---

# Delegate selectively

Use Roles and Routing in the project's `.harness/project.md`. Check References
only for missing inputs. Respect user choices and available permissions.
Handle small edits, known answers and single-command checks directly.
Avoid nested calls. When delegation is unavailable, run available checks
and disclose missing independent work.

Choose one implementer per assignment by scope. Use both in parallel only
with an agreed contract, independent outcomes and disjoint write paths.
Give each shared file one owner.
Check prerequisites before dependent steps. Keep unresolved choices with Main.

## Assignment

Before dispatch, Main must assess each implementer separately. Request
`high` for this assignment if correctness depends on interacting business
rules, concurrency or complex dependencies such as ordered updates across
services. Keep the role default for routine changes with a clear contract.
A parallel assignment does not raise the other implementer's effort.

- Give the task ID, outcome, acceptance criteria, relevant stack and an example.
- Specify contract and consumer paths, writable files, exclusions and dependencies.
- Share the pre-edit baseline and check command. Reuse applicable evidence.
- Pass the current conversation language and respect any report override.

## Integration

Require changes with `path:line`, assumptions, open decisions and verification
commands with `PASS`, `FAIL` or `NOT RUN` and actual outcomes. Check unverified
criteria and cross-module consumers on the integrated code. Resolve conflicting
edits with the owner. Main alone updates plans, decisions and progress.
