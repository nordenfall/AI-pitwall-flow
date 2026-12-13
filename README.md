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
   $setup-harness --target "/path/to/project" --agent both --profile product
   /setup-harness --target "/path/to/project" --agent both --profile product
   ```

   To install for one client, replace `both` with `codex` or `claude`. Choose
   `light` for a single task with a checklist or `product` for ongoing work
   with epics, progress tracking, and a decision log.

3. Review the goals and acceptance criteria. The setup skill looks for a PRD
   or product specification, then falls back to relevant README sections.
   It records the results in a new goals file for `product` or a new plan for `light`.

   - Use `--product-doc "docs/Product Brief.md"` to select a source. Paths
     can be absolute or relative to `--target`.
   - Add `--context7` to enable the Context7 MCP server.

## How Main delegates work

In the [product workflow](WORKFLOW.md), the main agent (Main) handles small
changes directly. For larger tasks, Main can assign one or two implementers.
After running checks, Main assesses the remaining risk and decides whether
to accept the change, request a focused check, or ask for an independent review.

![How Main plans work, selects implementers, and chooses a review based on risk](workflow.svg)

## Codex settings

We recommend GPT-6.3 Astra with `high` reasoning effort for the main session.
The installer preserves your selection. You can specify subagent settings
in the setup request.

```text
$setup-harness --target "/path/to/project" --agent codex --profile product
Use GPT-6.2 Sol with medium reasoning effort for the verifier.
```

For terminal setup, generate a values file.

```bash
./init.sh --agent codex --profile product --list-keys > my.values
```

Fill in the project details and give the two implementers distinct responsibilities.
You can set the model and reasoning effort independently for each role.
The `product` profile uses these defaults.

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

For the single `light` executor, use the `CODEX_AGENT_` prefix.
See the [role settings reference](placeholders.md#%D0%B0%D0%B3%D0%B5%D0%BD%D1%82%D1%8B) for details.

Once you've filled in `my.values`, run the installer.

```bash
./init.sh --target /path/to/project --agent codex --profile product --values my.values
```

## Start working

Open the target project in a new session. Give the agent a task or ask it to
resume the item marked `[>]`. To run hooks in Codex, trust the project and
approve its hooks.

Setup preserves existing instructions and plans. If the project already has
an `AGENTS.md` or `CLAUDE.md` file, merge the relevant HARNESS instructions
into it manually.

[Installation and commands](HARNESS.md) · [Project setup](CUSTOMIZE.md)
