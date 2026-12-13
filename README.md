# "PITWALL" HARNESS for Codex and Claude Code

This multi-agnet coding Harness gives Codex and Claude Code shared project instructions, agent roles,
and files that track work across sessions. Agents follow concise instructions
in English. Replies and new project records follow the language you use in
the conversation. If you switch languages, updates follow your lead. Existing
history, section names, and tracking markers stay intact.
Chat setup localizes new project records. Running `init.sh` directly uses the
bundled English templates and your configured headings for the initial files.

## Quick start

You'll need Bash and Python 3.9 or later on Linux or macOS. To use Codex
project hooks, the target directory must be a Git repository.

1. Open this repository in Codex or Claude Code. Choose a separate target
   directory. It can be empty or contain an existing project.
2. Run the first command in Codex chat or the second in Claude Code.

   ```text
   $setup-harness --target "/path/to/project" --agent both
   /setup-harness --target "/path/to/project" --agent both
   ```

   To install for one client, replace `both` with `codex` or `claude`.

3. Review the goals and acceptance criteria in the new goals file. Setup uses
   the task you describe, a product specification, or relevant README sections.
   You can start with one fix and add larger tasks later.

## Setup commands and flags

These examples use every installation flag available in chat. Replace the
paths, preview the plan, then remove `--dry-run` to install.

**Codex**

```text
$setup-harness --target "/path/to/project" --agent both --decision-mode guided --product-doc "docs/Product Brief.md" --dry-run
```

**Claude Code**

```text
/setup-harness --target "/path/to/project" --agent both --decision-mode guided --product-doc "docs/Product Brief.md" --dry-run
```

| Flag | Values and behavior |
| --- | --- |
| `--target PATH` | A separate project directory. Quote paths containing spaces. |
| `--agent CLIENT` | `codex`, `claude` or `both`. Either chat client can install either integration. |
| `--decision-mode MODE` | `key` (default for new projects) or `guided` for learning. [Compare modes](#how-much-to-discuss). |
| `--product-doc PATH` | Chat only. Use an absolute path or one relative to `--target`. Omit for automatic discovery. |
| `--dry-run` | Preview installation or updates without writing to the target. |
| `--update-skills` | Update all six installed skills. |
| `--update-skill NAME` | Update one of `planning`, `delegation`, `verification`, `debugging`, `project-memory` or `add-subagent`. |

**Skill updates** use one update flag per command. Omit `--agent` to cover
all installed clients or select an installed client. Leave out
`--decision-mode` and `--product-doc`. Either chat prefix works for both examples.

```text
$setup-harness --target "/path/to/project" --update-skills --dry-run
/setup-harness --target "/path/to/project" --agent claude --update-skill verification --dry-run
```

<details>
<summary>Terminal examples and flags specific to <code>./init.sh</code></summary>

Run from the HARNESS repository. Generate a template, fill in the
[project values](placeholders.md), then preview the installation.

```bash
./init.sh --agent both --decision-mode guided --list-keys > my.values
# Fill in my.values before running the next command.
./init.sh --target "/path/to/project" --agent both --decision-mode guided --values my.values --dry-run
```

| Terminal flag | Behavior |
| --- | --- |
| `-h`, `--help` | Show command help and exit. |
| `--list-keys` | Print the configuration template. Add `--target PATH` to include saved role settings. |
| `--values FILE` | Read `KEY=value` lines from a file. |
| `--values-json FILE` | Read a JSON object with string values as an alternative to `--values`. |

The installer reuses saved clients and defaults to `claude` on a fresh
install if you omit `--agent`. Choose at most one values file. For
[skill updates](#update-skills), omit both values flags, `--list-keys`
and `--decision-mode`.

</details>

## How much to discuss

| Mode | Before implementation | After implementation |
| --- | --- | --- |
| `key` (default) | Choose major architecture, contracts, data handling and costly commitments. Main handles reversible details. | Get a short summary of the approach and its main trade-off. |
| `guided` | Approve the component plan before an epic starts. Discuss meaningful technical choices before dependent work begins. | Main explains each verified component in the main thread and waits for your go-ahead before the next one. |

For a learning project, add `--decision-mode guided` to either setup command.
To switch for one task, tell Main “Walk me through this change in guided mode”
or “Ask me only about key decisions for this task.” To switch permanently,
change `DECISION_MODE` under **Decision mode** in `.harness/project.md`.

For a [guided epic](WORKFLOW.md#guided-epic-approval), Main groups subtasks
in `TASKS.md` by learning objective and shows you the walkthrough stops.
You can split, merge or reorder components before approving the plan.

The decider advises Main. Main asks you, including when a new trade-off
appears mid-task. [See the same task in both modes](WORKFLOW.md#decision-modes).
During a [guided walkthrough](WORKFLOW.md#guided-walkthroughs), ask as many
questions as you want. Say “continue” when you are ready for the next component.

## How Main handles a task

Main chooses who implements the change based on scope, then selects a review
based on the remaining risk. Even a one-line permission change can warrant
independent review. Both clients follow the same [workflow](WORKFLOW.md).
The diagram shows the recommended Codex models and effort levels.

![Main handles small edits directly, uses planning for dependencies and delegation for assignments, then selects a review by risk. Debugging can start at any step.](workflow.svg)

Main chooses [checks by risk](WORKFLOW.md#implement-and-check). A local,
low-risk fix gets targeted tests before and after editing, then lint.
Run the full suite after cross-module changes and before closing a code
epic. Critical or uncertain changes require full tests before and after.
For prose alone, check content and links.

Implementers always report changes and verification. Add assumptions and
open decisions only when relevant. Main groups related steps by outcome
and saves a checkpoint before pausing unfinished work. During diagnosis,
try a cheap test that separates possible causes before calling a reviewer.

## Skills on demand

Before installing HARNESS or updating a project's skills through an agent,
load [`setup-harness`](.agents/skills/setup-harness/SKILL.md) in this repository.
The target project gets [six reusable skills](WORKFLOW.md#skills-on-demand).
At each stage, Main must load the skills whose
[conditions](templates/project/AGENTS.md#required-skill-triggers) apply.
Starting a subagent is a separate decision. Before each call, Main checks
the [effort rules](WORKFLOW.md#subagent-effort) for that assignment.

![Skill map. This repository provides setup-harness. The target project provides planning, delegation, verification, debugging, project-memory and add-subagent.](skills.svg)

For example, Main loads `debugging` before investigating a flaky test.
A routine progress entry needs no skill. Closing an epic requires `project-memory`.

## Update skills

Both clients read project paths, checks, role assignments and references from
`.harness/project.md`. Each client gets the same skill files. After updating
this HARNESS checkout, preview and apply updates from its root.

```bash
./init.sh --target "/path/to/project" --update-skills --dry-run
./init.sh --target "/path/to/project" --update-skills
```

To update just one procedure, use `--update-skill verification` in place of
`--update-skills`. Updates preserve local edits and show a diff on conflict.
For existing projects, also [merge the updated instructions](CUSTOMIZE.md#update-an-installation)
for check scope, reporting and progress. Skill updates preserve those files.
See [update behavior](HARNESS.md#update-skills) for client selection and exit
codes. Projects using the former `product-workflow` skill need a
[one-time migration](CUSTOMIZE.md#switch-to-modular-skills).

## Codex settings

We recommend GPT-6.3 Astra with `high` reasoning effort for the main session.
The installer preserves your selection. You can specify subagent settings
in the setup request.

```text
$setup-harness --target "/path/to/project" --agent codex
Use GPT-6.2 Sol with medium reasoning effort for the verifier.
```

For terminal setup, generate a values file.

```bash
./init.sh --agent codex --list-keys > my.values
```

Fill in the project details and give the two implementers distinct responsibilities.
You can set the model and reasoning effort independently for each role.
The installer provides these defaults.

```ini
CODEX_EXECUTOR_1_MODEL=gpt-6.2-sol
CODEX_EXECUTOR_1_REASONING_EFFORT=high
CODEX_EXECUTOR_2_MODEL=gpt-6.2-sol
CODEX_EXECUTOR_2_REASONING_EFFORT=high
CODEX_DECIDER_MODEL=gpt-6.3-astra
CODEX_DECIDER_REASONING_EFFORT=high
CODEX_VERIFIER_MODEL=gpt-6.2-sol
CODEX_VERIFIER_REASONING_EFFORT=high
CODEX_REVIEWER_MODEL=gpt-6.3-astra
CODEX_REVIEWER_REASONING_EFFORT=high
```

See the [role settings reference](placeholders.md#agent-roles) for details.

Once you've filled in `my.values`, run the installer.

```bash
./init.sh --target /path/to/project --agent codex --values my.values
```

## Claude Code settings

We recommend Opus 5.5 at `high` for Main. Select it in your session.
The installer writes the following defaults to new subagent definitions
in `.claude/agents/`. Use `--agent claude` with the commands above or
request overrides in chat with `/setup-harness`.

```ini
CLAUDE_EXECUTOR_1_MODEL=claude-sonnet-5-5
CLAUDE_EXECUTOR_1_REASONING_EFFORT=medium
CLAUDE_EXECUTOR_2_MODEL=claude-sonnet-5-5
CLAUDE_EXECUTOR_2_REASONING_EFFORT=medium
CLAUDE_DECIDER_MODEL=claude-opus-5-5
CLAUDE_DECIDER_REASONING_EFFORT=high
CLAUDE_VERIFIER_MODEL=claude-sonnet-5-5
CLAUDE_VERIFIER_REASONING_EFFORT=medium
CLAUDE_REVIEWER_MODEL=claude-opus-5-5
CLAUDE_REVIEWER_REASONING_EFFORT=high
```

Main requests `high` for complex implementation or verification work.
The decider and reviewer have separate [conditions for `xhigh`](WORKFLOW.md#subagent-effort).
See [Claude Code subagent effort](https://code.claude.com/docs/en/sub-agents#choose-an-effort-level)
for client requirements and overrides. Check the
[field reference](placeholders.md#claude-code) for legacy settings.
To change existing roles, edit their front matter and keep the corresponding
values in `.harness.values` in sync. Reinstallation preserves existing files.

## Start working

Open the target project in a new session. Give the agent a task or ask it to
resume the item marked `[>]`. To run hooks in Codex, trust the project and
approve its hooks.

Goals, tasks, progress and decisions live in four shared files. Main creates
archives on the first entry. Agents search decision and pitfall indexes before
reading matching records.

## Existing installations

Remove the old profile flag from saved commands. Projects with separate task
and progress files can reuse their saved settings. For older projects with
one combined plan, follow the [migration guide](CUSTOMIZE.md#migrate-a-combined-plan)
before running the installer.

Setup preserves existing instructions, hooks, role definitions and plans.
To adopt the new rules, [merge the updated instructions](CUSTOMIZE.md#update-an-installation)
with your local changes.

[Installation and commands](HARNESS.md) · [Project setup](CUSTOMIZE.md)
