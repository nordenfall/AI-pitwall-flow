# How Main handles a change

Main owns the outcome, planning, contracts, integration, acceptance and project
records. The same workflow applies to Codex and Claude Code. Two decisions
are independent. Who should implement the change? How much review does it need?

![When Main uses each project skill, assigns implementers and requests review](workflow.svg)

## Skills on demand

[Main's instructions](templates/project/AGENTS.md#required-skill-triggers)
define when each skill is required. Before each matching action, Main must
load and follow the relevant instructions. Reuse them while current and in
context. Recheck the conditions when scope, risk or evidence changes.

| Skill | Load before | Result |
| --- | --- | --- |
| [planning](templates/skills/planning/SKILL.md) | Starting an epic, consulting on a choice or planning dependencies and contracts | Ready tasks, contract decisions and explicit blockers |
| [delegation](templates/skills/delegation/SKILL.md) | Preparing an implementation or exploration assignment | Scoped assignments, ownership and evidence for integration |
| [verification](templates/skills/verification/SKILL.md) | Starting a requested review, assessing complex evidence or routing a specific concern or material risk | One review route and an acceptance decision |
| [debugging](templates/skills/debugging/SKILL.md) | Investigating unexplained or intermittent failures, conflicting evidence or competing causes | Reproduction, competing explanations and a distinguishing test |
| [project-memory](templates/skills/project-memory/SKILL.md) | Editing decisions, pitfalls or indexes, reconciling history, archiving or closing an epic | Linked records and archives |
| [add-subagent](templates/skills/add-subagent/SKILL.md) | Designing, creating or porting a persistent role on request | A client-specific role definition |

For example, Main can fix and test a simple validation bug directly. An
intermittent failure requires `debugging` before investigation. If the fix
changes permissions, `verification` guides the independent review. A routine
progress entry needs no archive procedure.

Use the relevant sections of the target's
[project settings](templates/project/.harness/project.md) for paths, checks,
role assignments and references. Only Main owns project records. Subagents
stay within the permissions of their role even when using a skill.

## Start with the request

| Situation | First step |
| --- | --- |
| A question or a single check | Main answers directly or runs the command. |
| A small change with a clear outcome | Main inspects the relevant code, makes the change and records the result under general updates. Skip epic planning. |
| Work in progress | Find `[>]` in the active section of the task file. Read the completed work, next step and relevant progress entries. If there is no checkpoint, look for unfinished work in the active epic. |
| A new epic | Read the plan header, open a progress section for the epic and resolve only the decisions needed for the next work. |

Consult the goals file when the requirements or acceptance criteria matter.
All agents search the decision index by ID or topic and the pitfall index by
symptom before reading individual records. Retrieve a decision by ID or an
archived account by date and symptom. Read an entire indexed file only when
the task explicitly requires it.

## Decision modes

Main reads the shared project setting and honors a task-specific override.
A one-task override survives a checkpoint and ends when the task closes.
Use the current conversation language. The decider compares alternatives
when analysis is useful. Main can handle a simple choice directly. Only
Main asks the user and records the result.

| Decision | `key` (default) | `guided` |
| --- | --- | --- |
| New architecture, stack, external contract, persistence, permissions or costly commitment | Ask before committing. Recommend an option and explain its main trade-off. | Ask before committing. Explain the concepts, viable alternatives and consequences with an example. |
| A reversible local choice with real trade-offs | Decide within scope and summarize important choices. | Explain the algorithm, data flow, error policy or test strategy and get agreement first. |
| Established convention, formatting, trivial naming | Follow the convention. | Follow the convention. Explain it if useful to the walkthrough. |
| A discovery invalidates an agreement | Reopen the affected choice. | Reopen it and show what changed in the code or evidence. |

For example, imagine a CSV importer. In both modes, ask whether a bad row
should reject the file or allow a partial import. That changes what users
see. Once the user chooses atomic imports, a local buffering strategy can
remain open.

- In `key`, Main can choose a bounded buffer within the approved memory limit
  and summarize the trade-off after verification.
- In `guided`, Main explains buffering versus streaming to a transaction,
  shows what happens when row 50 fails and recommends a choice. Wait for
  the user before writing dependent code. Afterward trace row 50 through
  the actual functions and link the test that proves no rows were committed.

Group related questions and accept explicit delegation of a particular
choice. Reuse settled decisions. Silence or a proposed record never grants
approval. If a new choice surfaces during coding, debugging or review, pause
only dependent work, even for a small edit without subagents. Implementers
send the alternatives to Main. Main consults the user, records durable
decisions and resumes affected assignments with the agreed constraints.
Check the final diff against these decisions before accepting it.

## Guided epic approval

For a `guided` epic, Main proposes the full breakdown in the active section
of `TASKS.md` (or your configured task file). Each component covers one
independently testable behavior and one topic you can learn in a single
walkthrough. Group its implementation and tests together. Split a feature
when its parts need separate explanations.

For example, a CSV importer might have this plan.

```markdown
### E7 — CSV import
Plan: proposed

#### C1 — Validate rows
Learn: How validation turns input into a typed row or an error
Outcome: A bad date identifies the failing row
Depends on: none
- [ ] E7.1  Parse and validate the date (Main)
- [ ] E7.2  Test the error location (Main)
Check: ./scripts/test.sh -k row_validation passes
Walkthrough: Trace a bad date on row 50 to its error message

#### C2 — Save the batch
Learn: How a transaction protects an all-or-nothing import
Outcome: A failed write leaves no partial records
Depends on: C1
- [ ] E7.3  Write the batch in a transaction (Main)
- [ ] E7.4  Test rollback on a failed write (Main)
Check: ./scripts/test.sh -k batch_rollback passes
Walkthrough: Follow a failed insert through rollback and inspect the table
```

Main shows the sequence, grouped work, checks and stopping points in the
main thread and asks you to approve or revise them. No component may be
implemented or assigned while approval is pending. A checkpoint preserves
the wait across sessions. Upon explicit approval, Main marks the plan
`approved` and can start the first component. Technical decisions and
later walkthroughs still need their own discussion.

If boundaries, order or learning objectives change materially, Main preserves
completed work and brings the revised plan back for approval. Routine edits,
standalone tasks and `key` mode require no epic approval.

## Guided walkthroughs

In `guided`, a component is one coherent behavior you can check and explain.
It can span several files, tests and subtasks. For the CSV importer, Main
could finish row validation, discuss it with you, then implement storage.

1. Main integrates the current component and completes its checks and any
   required review. Independent agents can work in parallel within that
   component. Leave later components unassigned.
2. Main explains the result **in the main thread**, including solo work.
   Trace a concrete input through the changed functions, link the relevant
   code and test by file and line, and explain the trade-off, observed result
   and remaining limitations. For example, show where row 50 is rejected and
   which test checks the error. Leave storage guarantees for the storage test.
3. Invite questions. If another component remains, save the pending pause
   in the existing `[>]` checkpoint and end the turn. Answer questions in the
   same thread. Start or assign the next component only when the user explicitly
   says to continue. A question, silence or a new session leaves the pause in place.

Walk through the last component as well. No extra approval is needed just
to finish the task. The default `key` mode has no walkthrough pause.

## Plan an epic

1. **Define behavior.** Main identifies expected outcomes, dependencies and
   open questions. Check accepted decisions first. Apply the consultation
   rules above. A `proposed` decision stays pending until resolved.
2. **Plan implementation.** For ready components, specify contracts, file
   ownership, execution order, acceptance criteria and verification commands.
   Keep atomic tasks intact. For changes across modules, trace the behavior
   from entry point to consumer and plan a final integration check.

If the necessary decisions already stand, start at step 2. In `guided`,
follow [epic approval](#guided-epic-approval) after step 2. For example, while
the decider evaluates queue options, Main can plan upload validation. Work
that depends on the broker waits for the choice. Keep dependent assignments
in the same main session until a recorded handoff condition is met.

## Implement and check

Choose the smallest set of checks that covers the change. Combine applicable
rows. A one-line permission change is critical. If impact is unclear or a
targeted run cannot cover the affected behavior, use the full suite.

| Scope | Before editing | Before acceptance |
| --- | --- | --- |
| Prose only | No test baseline | Check content and links |
| Local change with known low risk | Targeted tests | Targeted tests and lint |
| Cross-module change | Tests for affected modules | Full suite, consumer scenario and lint |
| Critical change or uncertain impact | Full suite | Full suite and lint |
| Closing an epic involving code | Reuse the applicable baseline | Full suite and lint on the integrated result |

Use `./scripts/test.sh` without arguments for the full suite. For targeted
tests, pass the project's runner arguments, for example
`./scripts/test.sh -k 'api and auth'` with pytest. Arguments replace the
defaults. Run `./scripts/lint.sh` after the selected tests. Follow any
stricter project requirements. Check types and affected consumers where
applicable. If the scope grows, expand the checks and report any missing
baseline. Never present a post-edit run as the original baseline.

Main shares the baseline once. Distinguish existing failures from regressions.
For uncovered behavior, first write a failing test. Investigate suspect tests
separately. Reuse passing results only for unchanged inputs and conditions.
For example, a full run on the final integrated code can also cover epic
closure. Required checks must pass.

Main can work alone, delegate one component or assign both implementers to
independent outcomes. Parallel changes require an agreed contract and disjoint
write paths. In `guided`, keep them within the current component. Give each
shared file one owner. Avoid nested delegation.

Include the decision mode, settled choices, task ID, outcome, criteria, stack, example,
contract, allowed paths, scoped checks and conversation language. Main owns
integrated checks. Each implementer returns **Changes** with `path:line` and
**Verification** with commands, results and gaps. Include **Assumptions** and
**Open decisions** only when relevant. Explain how to verify assumptions in
the report. Reserve code comments for lasting, non-obvious constraints.

## Select one review route

Choose by the highest remaining risk after checks. A one-line permission
change can warrant independent review even when Main implemented it alone.

| Remaining risk | Route | What to supply |
| --- | --- | --- |
| Local behavior is verified | Main accepts directly | Evidence for each criterion |
| A specific doubt, such as retry handling | Verifier tests the hypothesis and looks for counterexamples | Focused question, contract, paths and observed behavior |
| High impact or questionable assumptions | Reviewer inspects the final change in a fresh context | Original requirement, criteria, accepted decisions, comparison base and diff scope. Omit discussion history and author conclusions. |

Skip sequential reviews by default. Recheck affected scenarios after fixes.
Change the route only if a material risk emerges. If delegation is unavailable,
run the available checks and disclose any missing independent review.

## Diagnose before escalating

When several explanations fit, predict how their results would differ and
run the cheapest safe check available. For example, compare the same input
before and after parsing to separate a parsing error from a validation bug.
Stop investigating once the cause is confirmed and proceed to a regression test.

Consider expert analysis only if conflicting evidence or competing causes
still block a decision, no cheap distinguishing check remains and independent
reasoning could help. If a log or permission is missing, seek that input.
Main supplies verified facts and tested hypotheses to the reviewer, then runs
any proposed check within its permissions. Keep inconclusive cases open.
A retry count alone never triggers escalation.

## Subagent effort

Before each call, Main applies the [shared rule](templates/project/AGENTS.md#subagent-effort)
and the relevant skill. Respect user settings and keep the role default
unless a rule applies. Raise effort only when the current level falls below
the requested level. Task size and retry count alone never justify a raise.

| Role and skill | Request for this assignment | Trigger |
| --- | --- | --- |
| Decider · `planning` | `xhigh` | An open technology choice is hard to reverse and requires a trade-off between conflicting constraints. |
| Each implementer · `delegation` | `high` | Correctness depends on interacting business rules, concurrency or complex dependencies. Assess each assignment separately. |
| Verifier · `verification` | `high` | The check crosses module boundaries or tests a complex invariant. A simple lookup may use `medium`. |
| Reviewer · `debugging` | `xhigh` | Only for [expert diagnosis](#diagnose-before-escalating) after cheap checks are exhausted. Ordinary independent review keeps the default. |

If the client cannot override effort for one assignment, keep the configured
level and report the limitation. Leave saved settings and Main's effort intact.
Log the role, requested level and reason with the task outcome. State whether
the change was confirmed. Existing projects need both the updated skills and
the [merged manifest](CUSTOMIZE.md#update-an-installation).

## Codex model settings

| Role | Usual choice | When to change it |
| --- | --- | --- |
| Main | Astra 6.3 `high` recommended | The user selects the session model and effort. |
| Decider | Astra 6.3 `high` | Request `xhigh` for the architectural trade-off above. |
| Two implementers | Sol 6.2 `high` each | Choose by scope. |
| Verifier | Sol 6.2 `high` | May use `medium` for a simple lookup. |
| Reviewer | Astra 6.3 `high` | Request `xhigh` for one expert investigation. |

The installer sets [role defaults](README.md#codex-settings). One-off effort
changes depend on client support. The workflow is a set of instructions.
The client controls tool access and whether delegation is available.

## Claude Code model settings

Use [Claude Code role defaults](README.md#claude-code-settings) for new roles.
We recommend Opus 5.5 at `high` for Main. The user selects the session settings.
Decider and reviewer use Opus 5.5 at `high`. Both implementers and the verifier
use Sonnet 5.5 at `medium`. Apply the same assignment rules above.

## Record the outcome

- Report `PASS`, `FAIL` or `NOT RUN` for each command. Resolve failures before
  review. For skipped checks, give the reason and run an alternative or
  document the gap. Keep blockers open.
- Update each tracked status as it changes. Group related steps into one
  progress entry per verified outcome, including task IDs, paths, commands,
  results, review route, residual risk and any escalation reason. Record the
  baseline once. Keep failures, rollbacks and blockers visible.
- Before pausing or handing off unfinished work, save pending progress and
  record completed work and the next step under `[>]`.
- When an epic closes, archive the expanded plan, summarize the outcome in the
  backlog and list pending manual checks separately. Keep the most recently
  closed epic in progress and move earlier closed sections to the archive.
  Create each archive on its first entry.
- After editing decisions or pitfalls, run `python3 scripts/check_harness_indexes.py`.
