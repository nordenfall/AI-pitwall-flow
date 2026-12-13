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
| [planning](templates/skills/planning/SKILL.md) | Starting an epic, choosing technology or planning dependencies and contracts | Ready tasks, contract decisions and explicit blockers |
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

## Plan an epic

1. **Define behavior.** Main identifies expected outcomes, dependencies and
   open questions. Check accepted decisions first. Ask the decider to compare
   options only for unresolved technology choices. A `proposed` decision is
   pending. Main records the decision once it is accepted.
2. **Plan implementation.** For ready components, specify contracts, file
   ownership, execution order, acceptance criteria and verification commands.
   Keep atomic tasks intact. For changes across modules, trace the behavior
   from entry point to consumer and plan a final integration check.

If the necessary decisions already stand, start at step 2. For example, while
the decider evaluates queue options, Main can plan upload validation. Work
that depends on the broker waits for the choice. Keep dependent assignments
in the same main session until a recorded handoff condition is met.

## Implement and check

Before a new code task, Main runs `./scripts/test.sh`, records the baseline
once and shares it with implementers. Reuse a baseline only while it still
applies. Group related failures and distinguish existing failures from
regressions. For uncovered behavior, write a failing test first. Investigate
suspect tests separately against the intended behavior.

Main can work alone, delegate one component or assign both implementers to
independent outcomes. Parallel changes require an agreed contract and disjoint
write paths. Give each shared file one owner. Avoid nested delegation.

An assignment includes the task ID, outcome, acceptance criteria, relevant
stack, example, contract, allowed paths, check command and conversation
language. Implementers report changes with `path:line`, assumptions, open
decisions and actual check results. Main updates project records.

After integration, run the full `./scripts/test.sh` without arguments, then
`./scripts/lint.sh`. Both must pass before accepting code. Check types and
the final consumer scenario where applicable. For prose-only changes,
verify the content and links.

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

If evidence conflicts with the contract or multiple causes remain plausible,
Main requests a separate expert review when available. Give the reviewer verified facts
and tested hypotheses. Main runs the distinguishing test and resumes the
original step. A retry count alone never triggers escalation.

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
| Reviewer · `debugging` | `xhigh` | Evidence contradicts the contract or multiple causes still fit after testing hypotheses. Ordinary independent review keeps the default. |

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
- Update tracked tasks immediately. Log the verified result, paths, commands,
  review route, residual risk and any escalation reason. Before a handoff,
  record completed work and the next step under `[>]`.
- When an epic closes, archive the expanded plan, summarize the outcome in the
  backlog and list pending manual checks separately. Keep the most recently
  closed epic in progress and move earlier closed sections to the archive.
  Create each archive on its first entry.
- After editing decisions or pitfalls, run `python3 scripts/check_harness_indexes.py`.
