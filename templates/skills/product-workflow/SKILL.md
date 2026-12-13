---
name: product-workflow
description: Plan and close HARNESS epics, resolve questions, update indexes, delegate, review changes and locate project references.
---

Main owns planning, contracts, integration, acceptance and state files.
Respect user model and effort choices. Suggested Codex main session: Astra 6.3 high.
Follow the current conversation language for replies and record updates unless
explicitly overridden. Pass that language to each agent. Adapt reports and drafts
before recording them. Preserve existing labels and history, including moved
archive entries. Identify sections by purpose in the file's own language.

## Start work

For a small standalone change with clear acceptance criteria, skip epic
planning. Main implements it directly and follows the same risk-based review.
For new code work, record the pre-edit test command and result in
`{{PROGRESS_FILE}}` once. Use the epic section or general updates for standalone
changes. Split relevant failures into subtasks by cause when planning an epic.
Share the baseline with each implementer. Avoid duplicate runs on unchanged code.

## Plan the epic

When taking an epic from the backlog in `{{TASKS_FILE}}`, read the plan header
and start `## <epic ID>` in `{{PROGRESS_FILE}}`. Keep atomic tasks intact.
If all required decisions stand, skip to step 2.

1. **Functional decomposition.** Identify expected behavior, dependencies
   and open questions. Check relevant decisions via `{{DECISIONS_FILE}}` →
   `{{INDEX_SECTION}}`. Resolve architectural
   questions before detailing affected work. Ask `{{DECIDER_AGENT}}` to recommend
   technology only for open choices. A `proposed` choice is still pending.
   Continue independent work without assuming an unapproved technology.
2. **Technical decomposition.** Define contracts and edit boundaries for ready
   components. Record atomic subtasks, order, parallel work, acceptance criteria
   and verification commands in `{{TASKS_FILE}}`.

Trace cross-module changes from entry point to consumer in code. In the integration
check field, name the modules and expected consumer behavior. Find or plan a check and run
it against the final code before closing.

Keep dependent work in one main chat while a contract question affects multiple
assignments. In the handoff field specify a verifiable condition for independent work.
Once met, another chat may resume at the checkpoint. Record results in
`{{PROGRESS_FILE}}`, architecture decisions and rationale in `{{DECISIONS_FILE}}`.
Link from the plan.

Check `(? {{QUESTION_PREFIX}}<N>)` in the open questions section. Ask the user
when the answer matters or record a reversible assumption at `[>]`. After an
answer remove both marker and question, log the fact in progress and record
non-obvious decisions.

## Delegate selectively

{{AGENT_ROUTING_TABLE}}

Handle small edits, known answers and single-command checks yourself.
Delegate independent work or broad exploration with a concise deliverable
only when permitted and available. Avoid nested calls. Otherwise run available
checks yourself and disclose any missing independent review.

- Assign ready work to `{{EXECUTOR_1_NAME}}` or `{{EXECUTOR_2_NAME}}` by scope.
  Parallelize only with an agreed contract, independent outcomes and disjoint
  write paths. Assign one owner per shared file. Verify prerequisites before
  dependent steps.
- Supply ID, outcome, criteria, relevant stack, code example, contract with paths,
  edit limits and check command. Require changes with file and line, assumptions,
  open decisions, commands and actual results. Main updates project records.

## Check and accept

Integrate changes. For code, run the full `./scripts/test.sh` without arguments,
then `./scripts/lint.sh`. Check applicable types and integration scenarios.
Reuse evidence only for unchanged code and conditions. Address FAIL before
review. For NOT RUN identify why, run an alternative or document the gap.

Choose one route per complete change by highest remaining risk.

- Local, verified behavior — accept directly.
- Specific doubt such as retries or compatibility — ask `verifier` a focused
  question with contract, paths and observed behavior. Request counterexamples
  beyond the hypothesis. Use medium for simple lookups or high for cross-module
  analysis where supported.
- High impact (irreversible migration, permissions, payments) or questionable
  framing — give `reviewer` a fresh context with original requirement, criteria,
  accepted decisions, comparison base and final diff scope. Exclude discussion
  history and participants' conclusions.

Avoid sequential reviews by default. Reroute for new material risk. After fixes
recheck affected scenarios and dependencies. Repeat full review only if risk changes.

At any stage gather missing facts, fix environment issues within authority or
return a reproduction to the owner. Retry count alone never warrants escalation.
If evidence contradicts the contract or multiple causes remain plausible, give
`reviewer` a separate expert task with facts and tested hypotheses. Request
Codex xhigh for that call only if available, otherwise use the available effort.
Run the distinguishing test and resume the interrupted step.

Match criteria to final evidence. Never count FAIL or NOT RUN as success.
Keep blockers open. Log review route, outcome, residual risk and any escalation
reason in `{{PROGRESS_FILE}}`.

## Close and maintain records

- Create each archive only when writing its first entry. Keep existing records.
  Use a descriptive title in the conversation language. When creating
  `{{PROGRESS_ARCHIVE_FILE}}`, include the exact heading `{{PITFALLS_FULL_SECTION}}`
  once, even if the first entry is a closed epic. Give each epic its own
  level-two heading. Store full decisions in `{{DECISIONS_ARCHIVE_FILE}}`
  before shortening them, preserving their IDs.
- Follow plan and progress headers. Move the expanded epic to `{{TASKS_ARCHIVE_FILE}}`.
  Record the outcome in the backlog and pending manual checks in their section.
  Retain the previous epic in progress. Move older closed sections to
  `{{PROGRESS_ARCHIVE_FILE}}`.
- Add the index row and decision body together. Use the same ID and status
  in both (`proposed`, `accepted` or `superseded by {{DECISION_PREFIX}}NNN`).
  On revision assign a new ID and update the old status in both places.
  Preserve the rationale.
- Append facts to their progress section. Log pitfalls as `date · lesson · symptom`
  under `{{PITFALLS_SECTION}}` and date the full account identically in the
  progress archive under `{{PITFALLS_FULL_SECTION}}`.
- After changing decisions or pitfalls run `python3 scripts/check_harness_indexes.py`.

## References on demand

{{REFERENCE_DOCS_TABLE}}
