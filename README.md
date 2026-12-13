# HARNESS for Codex and Claude Code

HARNESS gives Codex and Claude Code shared project instructions, agent roles,
and files that track work across sessions. Agents follow concise instructions
in English. Replies and new project records follow the language you use in
the conversation. If you switch languages, updates follow your lead. Existing
history, section names, and tracking markers stay intact.
Chat setup localizes new project records. Running `init.sh` directly uses the
bundled templates and your configured headings for the initial files.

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

   - Use `--product-doc "docs/Product Brief.md"` to select a source. Paths
     can be absolute or relative to `--target`.
   - Add `--context7` to enable the Context7 MCP server.

## How Main handles a task

Main chooses how much planning and delegation the task needs. The same
[workflow](WORKFLOW.md) applies to both clients.

| Task | What Main does |
| --- | --- |
| Small, self-contained fix | Edits the code directly, checks the result and logs it without creating an epic. |
| Larger feature | Defines expected behavior, asks the decider about open technology choices, then plans contracts and checks. |
| Independent components | Assigns one or two implementers. Parallel work requires an agreed contract and separate files. |

For code changes, Main runs the tests before editing and shares that baseline
with implementers. For behavior without coverage, start with a failing test.
Run the full `./scripts/test.sh` without arguments, then `./scripts/lint.sh`
before accepting the change. For documentation alone, verify content and links.

Review depends on remaining risk, even when Main wrote the code. Main can
accept a verified local fix, ask the verifier a focused question, or request
independent review for changes such as permission checks or data migrations.

![How Main plans work, selects implementers, and chooses a review based on risk](workflow.svg)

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

See the [role settings reference](placeholders.md#%D0%B0%D0%B3%D0%B5%D0%BD%D1%82%D1%8B) for details.

Once you've filled in `my.values`, run the installer.

```bash
./init.sh --target /path/to/project --agent codex --values my.values
```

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
one combined plan, follow the [migration guide](CUSTOMIZE.md#миграция-единого-плана)
before running the installer.

Setup preserves existing instructions, hooks, role definitions and plans.
To adopt the new rules, [merge the updated instructions](CUSTOMIZE.md#обновление-инструкций)
with your local changes.

[Installation and commands](HARNESS.md) · [Project setup](CUSTOMIZE.md)
