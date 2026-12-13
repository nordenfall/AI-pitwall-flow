# Installing HARNESS

HARNESS installs shared instructions and project records for Codex and
Claude Code. One installation supports anything from a single fix to a
multi-session epic. See [how Main selects agents and review](WORKFLOW.md).

Use Bash and Python 3.9 or later on Linux or macOS. Choose a target directory
outside this repository. Neither directory may contain the other. Codex hook
commands use the target's Git root.

## Install from chat

Open this repository in your client. Use the first command in Codex or
the second in Claude Code.

```text
$setup-harness --target "/path/to/my project" --agent codex
/setup-harness --target "/path/to/my project" --agent claude
```

The `--agent` option selects the target integration. Use `both` to install both
clients. Include the task and any role or effort preferences in the request.
For a learning project, add `--decision-mode guided` or ask for guided
consultation in your own words. New projects default to `key` without a prompt.
For a preview, ask the skill to show the installation plan without writing files.

The [setup skill](.agents/skills/setup-harness/SKILL.md) inspects project
rules, manifests, checks and product documents. It looks for requirements
and acceptance criteria in a specification or relevant README sections.
For a single task, describe the outcome and how to verify it. The skill fills
a new goals file and proposes additions to existing goals in chat.

Use `--product-doc` in chat to choose a source explicitly. The path can be
absolute or relative to the target. This option belongs to the skill.

```text
$setup-harness --target "/path/to/project" --agent both --product-doc "docs/Product Brief.md"
```

## Install from the terminal

Run these commands from the HARNESS repository. Fill in the generated file
using the [configuration guide](CUSTOMIZE.md) and [field reference](placeholders.md)
before the preview.

```bash
./init.sh --agent both --list-keys > my.values
# Edit my.values before continuing.
./init.sh --target "/path/to/project" --agent both --values my.values --dry-run
./init.sh --target "/path/to/project" --agent both --values my.values
```

| Option | Behavior |
| --- | --- |
| `--target PATH` | Required for installation and preview. Optional for listing keys. |
| `--agent codex`, `--agent claude` or `--agent both` | Defaults to the saved clients, or Claude Code on a fresh install. |
| `--decision-mode key` or `--decision-mode guided` | Select [consultation depth](WORKFLOW.md#decision-modes) on installation. Overrides the values file. Omit during skill updates. |
| `--list-keys` | Prints fields for the selected clients. Shows saved model and effort settings or the defaults for each role. |
| `--values FILE` | Reads `KEY=value` lines. Use `@path` for a value stored in another file. |
| `--values-json FILE` | Alternative to `--values`. Reads a JSON object of literal strings, including multiline text. |
| `--dry-run` | Preview installation or skill updates without writing to the target. |
| `--update-skills` | Synchronize all catalogued skills for the installed clients. |
| `--update-skill NAME` | Synchronize one named skill. |

After installation, [change the mode in project settings](CUSTOMIZE.md#decision-mode).
Reinstalling with a conflicting mode stops before overwriting project files.

Explicit values take precedence over saved values, then defaults. Missing
required fields prompt in an interactive terminal and fail in unattended runs.
Installer messages use English. The installer saves settings in
`.harness.values` and stores multiline or
literal `@` values in `.harness-values/`.

A repeat installation adds missing files and refreshes saved settings. It
preserves existing project files, including modified instructions and hooks.
See [updating instructions](CUSTOMIZE.md#update-an-installation) and
[migrating a combined plan](CUSTOMIZE.md#migrate-a-combined-plan).

## What gets installed

| Component | Claude Code | Codex |
| --- | --- | --- |
| Entry point | `CLAUDE.md` imports `AGENTS.md` | `AGENTS.md` |
| Five initial roles | Markdown in `.claude/agents/` | TOML in `.codex/agents/` |
| Six [skills](WORKFLOW.md#skills-on-demand) | `.claude/skills/` | `.agents/skills/` |
| Hook registrations | `.claude/settings.json` | `.codex/hooks.json` |
| Initial client configuration | `.mcp.json` | `.codex/config.toml` |

Both clients share the same goals, tasks, progress and decisions files.
Main creates archives when the first record needs one. The installer reserves
their paths during validation. Existing client configurations stay intact.
Configure MCP servers and permissions in the client. `MCP_NOTE` and `DOCS_MCP`
supply text for the instructions.

## Update skills

Run from the HARNESS checkout that contains the desired skill versions.
The updater reads local files. It needs no network access or private values file.
For an installation without a registry, [switch to modular skills](CUSTOMIZE.md#switch-to-modular-skills)
first.

```bash
# Preview every registered client, then apply the same selection.
./init.sh --target "/path/to/project" --update-skills --dry-run
./init.sh --target "/path/to/project" --update-skills

# Update verification alone, or limit the operation to one installed client.
./init.sh --target "/path/to/project" --update-skill verification
./init.sh --target "/path/to/project" --agent codex --update-skill verification
```

Omit `--agent` to include all clients in `.harness/skills.json`. An explicit
client must already be installed. Use one update flag at a time. Omit
`--list-keys`, `--values` and `--values-json`. Chat setup accepts the same
update options, for example
`$setup-harness --target "/path/to/project" --update-skill debugging --dry-run`.

Each client has a separate version and SHA-256 per skill in the registry.
The local checkout supplies the desired content. Hashes decide whether a
file is safe to replace, even if two revisions share a version number.
Check the preview when using an older checkout.

| Installed copy | Result |
| --- | --- |
| Missing | Create the selected skill. |
| Identical to incoming | Register its version if needed. Leave the file untouched. |
| Matches the last registered hash | Replace with the incoming skill and record the new hash. |
| Locally changed or unregistered and different | Keep the file and the previous baseline. Show a unified diff from local to incoming. |

Conflicts return status 1, including in previews. A real run still applies
safe updates to the other selected copies. Invalid CLI arguments return 2.
A successful run returns 0. Writes are atomic per file. If interrupted,
rerun the same selection to reconcile files already copied.

Review conflicts locally. To adopt the incoming file, back up your edits,
move project-specific instructions into `.harness/project.md` where appropriate,
and make the selected copy identical to the source. Rerun the update to register
it. A customized copy remains protected while it differs from both versions.
Unrelated skills, records, project settings, agent definitions, models,
scripts and hooks are outside the update.

## Language and handoffs

Internal instructions use English. Replies and new project prose follow the
current conversation language unless the user explicitly requests another
language. Main passes that language to each agent. `REPORT_LANG` overrides
only subagent reports. Preserve existing history, headings, labels, IDs and
status tokens when the conversation changes language.

Chat setup localizes new records. Terminal setup uses the bundled English
text and the section headings you supply. In the target project, open a new
session and give Main a task or ask it to resume the item marked `[>]`.

## Checks and hooks

Main selects [checks by scope and risk](WORKFLOW.md#implement-and-check).
Pass runner arguments to `./scripts/test.sh` for a targeted run. For a full
installation check, run these commands from the target root.

```bash
./scripts/test.sh
./scripts/lint.sh
python3 scripts/check_harness_indexes.py
```

Trust the project and approve project hooks in Codex before relying on them.
Check existing registrations if setup preserved a local configuration.

- **Before reading files.** Both clients have a Bash guard for configured
  commands that print large files. Claude Code also guards unrestricted
  `Read` requests. Search first and read relevant ranges.
- **On the Stop event.** The index checker flags missing or duplicate decision
  IDs, missing index statuses and conflicting statuses when the body supplies
  one. It compares pitfall counts by date between progress and its archive.
  An empty index may have no archive. An existing archive must contain the
  configured full-account heading exactly once. The hook reports up to three
  issues. The standalone command lists all detected issues.

## Add a role

In the installed project, invoke `$add-subagent` in Codex or `/add-subagent` in
Claude Code. Specify the trigger, allowed paths, access and expected output.
For example, request a read-only agent to check test coverage for both clients.
If Codex prevents direct installation, the skill can stage a TOML file in the
project root and provide a command to register it.

## Maintain this repository

| Source | Purpose |
| --- | --- |
| [init.sh](init.sh) and [install.py](install.py) | Command entry point, rendering and validation |
| [skill_updates.py](skill_updates.py) and [installer_io.py](installer_io.py) | Skill selection, checksums, path validation and atomic writes |
| [templates/project](templates/project) | Main instructions, records, scripts and shared hooks |
| [templates/roles](templates/roles) | Four role prompts. One implementer template renders twice. |
| [templates/skills](templates/skills) | Workflow and agent creation skills |
| [templates/agents](templates/agents) | Client-specific files and hook registrations |

To release a procedure, edit its `SKILL.md`, bump its version in
[versions.json](templates/skills/versions.json) and run the tests. Catalog
entries are reusable single-file skills. Use the same name in the directory,
catalog and front matter. Keep project placeholders in the
[settings template](templates/project/.harness/project.md). Changes to
that template or the routing instructions require a separate project merge.

Run `python3 -m unittest discover -s tests -v` from this repository with
Python 3.11 or later. The tests use temporary target projects.
