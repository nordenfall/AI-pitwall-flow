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
For a `guided` epic, verify the approved epic plan and current checkpoint
in the task file before assigning implementation. Confirm approval to the
implementer and supply the component and subtask IDs. A pending plan
allows only research and planning.
In `guided`, scope all parallel work to the current component only. Give
each agent a stopping point. Never queue the next component in advance.
Wait for explicit continuation after Main's walkthrough before dispatching it.

## Assignment

Pass the active decision mode, settled choices and limits to every implementer.
Do not delegate implementation of choices awaiting the user. New major
choices in `key`, and meaningful technical choices in `guided`, pause only
dependent work. Return them to Main for consultation under `planning`.
Resume with the user's decision. A changed plan requires renewed consultation.

Before dispatch, Main must assess each implementer separately. Request
`high` for this assignment if correctness depends on interacting business
rules, concurrency or complex dependencies such as ordered updates across
services. Keep the role default for routine changes with a clear contract.
A parallel assignment does not raise the other implementer's effort.

- Give the task ID, outcome, acceptance criteria, relevant stack and an example.
- Specify contract and consumer paths, writable files, exclusions and dependencies.
- Share the applicable baseline and scoped checks. Main owns integrated
  acceptance. Avoid duplicate runs on unchanged inputs.
- Pass the current conversation language and respect any report override.

## Integration

Require changes with `path:line` and verification commands with `PASS`, `FAIL`
or `NOT RUN` and outcomes. Include assumptions and open decisions only when
relevant. Check outstanding criteria and affected consumers after integration.
Resolve conflicts with the owner. Check the diff against agreements and
consult the user on deviations before acceptance. Main alone updates
records, grouping related steps by outcome.
