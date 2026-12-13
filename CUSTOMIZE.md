# Configure HARNESS for a project

[Chat setup](HARNESS.md#install-from-chat) prepares the installer values for
you. For a terminal installation, run the commands below from the HARNESS
repository. Use a separate target directory for your application.

## Prepare the values

```bash
./init.sh --agent both --list-keys > my.values
```

Choose `codex` or `claude` in place of `both` for one client. Use the same
selection for the preview and installation. The [example file](harness.values.example)
lists both clients' fields. The [reference](placeholders.md) explains each field.

- Enter one `KEY=value` per line. For a multiline block, use
  `PROJECT_CONTEXT=@context.txt`. Paths after `@` are relative to the values
  file, or to the working directory at an interactive prompt. For literal
  strings beginning with `@` use `--values-json`.
- Keep the project summary short. Main and every role receive it. Write role
  descriptions, routing rules and internal instructions in English.
- Choose distinct project-relative paths for the four records and three
  archives. The installer checks all seven paths and creates the four active
  files. Use exact level-two headings, including `## `, for section fields.
- Give the implementers distinct scopes and write permissions. Assign shared
  files to one owner. Include the decider, both implementers, verifier and
  reviewer in routing. Describe when Main should handle the task directly.
- Configure real test and lint commands. The installer embeds command values
  in executable scripts, so review them before use. A missing check should
  explain the gap and return a nonzero status.

For example, a Python project using pytest and Ruff might use these entries.

```ini
TEST_INVOCATION=uv run pytest "$@"
TEST_DEFAULT_ARGS=-q
LINT_CHECK_INVOCATION=uv run ruff check .
LINT_FIX_INVOCATION=uv run ruff check --fix .
```

## Decision mode

Set `DECISION_MODE=guided` in the values file for a learning project. The
default is `key`. The `--decision-mode` flag takes precedence at setup.
Both clients use the same [consultation rules](WORKFLOW.md#decision-modes).

After installation, edit the line under **Decision mode** in
`.harness/project.md` or ask Main to change it for the project. Keep the
section heading. The installer reads the live setting when listing keys
and refreshes the saved copy on the next installation. A task-only request
leaves project files unchanged apart from any normal task records.

## Preview and install

```bash
./init.sh --target "/path/to/project" --agent both --values my.values --dry-run
./init.sh --target "/path/to/project" --agent both --values my.values
```

Review any files marked for preservation. Merge the relevant rules into
existing instructions and combine hook registrations without duplicating
commands. Keep `@AGENTS.md` in Claude's entry point. If saved settings are
local, exclude `.harness.values` and `.harness-values/` from version control.

## Project settings and reusable skills

| File in the project | Owner and purpose |
| --- | --- |
| `.harness/project.md` | Shared, editable project context, check commands, record paths and headings, role names, routing and references. Skills read relevant sections on demand. |
| `.harness/skills.json` | Installer-managed versions and SHA-256 baselines for each client. Keep it alongside the skill copies when sharing an installation. |
| `.harness.values` and `.harness-values/` | Saved installer inputs for setup, role rendering and adding clients. Keep private inputs local. |
| `AGENTS.md` and client role files | Immediate rules, skill triggers, permissions and role contracts. |

The installer renders the [settings file](templates/project/.harness/project.md)
once and preserves local edits. Routine changes to routing or reference tables
belong there. Keep copies of paths, names and commands in the active instructions,
saved settings, wrappers and hooks consistent when changing them. Editing this
file alone does not rename agents or records. Avoid secrets in shared rules.

[Skill updates](HARNESS.md#update-skills) copy reusable instructions verbatim.
They leave project bindings, custom agents and local settings intact.

## Verify the target

1. Open the target. Check the goals and acceptance criteria. Add larger items
   to the backlog and expand only the active epic. A standalone fix can go
   directly to implementation.
2. Run `./scripts/test.sh` with no arguments. Confirm the wrapper returns
   the runner's exit status. Try a supported filter with spaces, such as
   `./scripts/test.sh -k 'api and auth'` for pytest. Explicit arguments
   replace the default arguments.
3. Run `./scripts/lint.sh` and `python3 scripts/check_harness_indexes.py`.
   The lint wrapper uses the fix command only with `--fix`.
4. Open a fresh session in each installed client. Confirm it finds the shared
   instructions and can resume an existing `[>]` checkpoint. Approve project
   hooks in Codex and check the registrations in both clients.

## Add another client

From the HARNESS repository, select the additional client and the same
target. For example, to add Codex to a Claude Code installation, run

```bash
./init.sh --target "/path/to/project" --agent codex --dry-run
./init.sh --target "/path/to/project" --agent codex
```

Supply any missing client-specific fields at the prompt or through a values
file. Use `--list-keys` with the same target and client to inspect the field
list. It is a template, so avoid replacing saved values with blank entries.
Once both clients are installed, the saved client selection is `both`.
Keep shared constraints in `AGENTS.md`. Before switching clients, update
completed work and the next step under `[>]`.

## Switch to modular skills

For projects that have the old `product-workflow` skill, do this once.
For older single-plan projects, [migrate the plan](#migrate-a-combined-plan) first.

1. From this repository, run normal setup with the original target and saved
   clients. Preview with `./init.sh --target "/path/to/project" --dry-run`, then
   repeat without `--dry-run`. This adds the shared settings, registry and
   missing skills. It preserves old instructions and reports the legacy skill.
2. Compare each installed `product-workflow/SKILL.md` with the new procedures.
   Transfer local routing and reference changes into `.harness/project.md`.
   Merge the new Main triggers from a [reference installation](#update-an-installation)
   into the project's `AGENTS.md`. Update any custom instructions that still
   point to the old skill. Keep existing project rules.
3. Move the old skill directories out of `.agents/skills/` and `.claude/skills/`
   to a backup location after checking both copies. The installer never deletes
   them. Start a fresh session and check that Main finds the six new skills.
4. Run `./init.sh --target "/path/to/project" --update-skills --dry-run`.
   Review any conflicts before using the updater.

## Update an installation

To add decision modes to an older project, update the skills and merge the
Decision mode section of `.harness/project.md`, Main's `AGENTS.md` rules,
the decider and implementer prompts and any custom routing descriptions
from a reference installation. Choose `key` if no preference is specified.
Skill updates preserve these local files.

For [guided epic approval](WORKFLOW.md#guided-epic-approval) and walkthroughs,
update `planning` and `delegation`. Merge the guided rules in `AGENTS.md`,
the implementer prompts, the Claude agent guide and the task file header
including the **Guided epic plan** example. Preserve active tasks, IDs and
checkpoints. Agree on the remaining components of any ongoing guided epic
before resuming implementation.

For the [adaptive checks and reporting rules](WORKFLOW.md#implement-and-check),
[update the skills](HARNESS.md#update-skills) and merge the relevant sections
from the reference copy below. Compare `AGENTS.md`, the Checks section of
`.harness/project.md`, both implementer prompts per client, the Claude agent
guide and the instructions at the top of the task and progress files.
Preserve task IDs, checkpoints, local headings and existing entries.
Old `ASSUMPTION_MARKER` and `MARKER_LANG` values are ignored. New prompts
ask for assumptions in reports and leave routine code free of markers.

For projects with separate task and progress files, remove the retired
`--profile` option from saved commands. Run `./init.sh --target "/path/to/project"`
to add missing files. The installer removes the old `HARNESS_PROFILE=product`
metadata entry and preserves local instructions and project records.

To compare updated templates with your installed versions, render a reference
copy in an empty directory outside the project. For an existing two-client
installation, use the saved values file at its original location so its
relative references still resolve.

```bash
./init.sh --target "/path/to/empty-reference" --agent both --values "/path/to/project/.harness.values"
```

Compare Main's instructions, role definitions, installed skills, scripts and
hook registrations. Merge relevant changes while preserving project-specific
rules, configured headings, IDs, history and archives. Run the target checks
again. To rename a record or change its format, update the files, references,
checker and saved settings together.

## Migrate a combined plan

A saved `PLAN_FILE` or `HARNESS_PROFILE=light` indicates an older single-plan
installation. The installer stops before writing. Migration requires separating
the existing records.

1. Back up the project, including hidden settings and untracked files.
   Generate new values with `--list-keys` **without the old target**. Reuse the
   stack, commands and relevant role settings. Define both implementer scopes.
2. Install into a separate empty directory. Move goals and acceptance criteria
   into the goals file. Transfer the checklist, statuses, open questions and
   both checkpoint fields into tasks. Copy dated facts into progress.
3. Give each decision an ID. Preserve the date and rationale, and use the
   same status in the index and body. For each pitfall, add a summary to
   progress and a full account with the same date under the configured
   `PITFALLS_FULL_SECTION` heading in the progress archive.
4. Run `python3 scripts/check_harness_indexes.py` in the prepared directory
   and compare the migrated entries with the originals. Transfer the records,
   `.harness/` and new saved settings, including `.harness-values/` if present. Merge
   instructions, skills, scripts, roles and client settings. Retain a backup
   of the former implementer outside the active agents directory.
5. Verify the target checks and checkpoint. From the HARNESS repository,
   run `./init.sh --target "/path/to/project" --dry-run` to confirm the new
   layout is recognized before retiring the backup.
