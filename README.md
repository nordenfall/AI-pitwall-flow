# HARNESS Quick Start

HARNESS gives Codex and Claude Code shared project instructions and a way to
resume work across sessions.

## Set up a project

You need Bash and Python 3.9+ on Linux or macOS. Codex project hooks also
require a Git repository in the target folder.

1. Open the HARNESS repository in Codex or Claude Code. The target can be an
   empty folder or an existing codebase.
2. Run the matching command in your agent's chat.

   ```text
   $setup-harness --target "/path/to/project" --agent both --profile product
   /setup-harness --target "/path/to/project" --agent both --profile product
   ```

   Use the first line in Codex and the second in Claude Code. Set `--agent`
   to `codex` or `claude` to install for one client. Choose `light` for a
   single task with a checklist. Choose `product` for ongoing work with
   milestones, progress tracking, and a decision log.

3. Review the setup. The skill looks for a PRD or product spec, then falls back
   to relevant README sections. It records goals and acceptance criteria in
   the new goals file for `product` or in the new plan for `light`.

   - Add `--product-doc "docs/Product Brief.md"` to select a specific source.
     Relative paths are resolved from `--target`. Absolute paths also work.
   - Add `--context7` to enable the Context7 MCP server.

### Choose Codex models and reasoning effort

Codex and Claude Code share the same [product workflow](WORKFLOW.md).
Start with GPT-6.3 Astra at high effort in your main session. The installer
leaves your main model and effort unchanged. Main can finish a small task
alone. For larger changes it can call one or two implementers, then choose
a focused check or independent review based on risk.

![Adaptive workflow](workflow.svg)

To configure subagents, include their assignments in the setup request:

```text
$setup-harness --target "/path/to/project" --agent codex --profile product
Use GPT-6.2 Sol at medium reasoning effort for the verifier.
```

For terminal setup, generate the project values file:

```bash
./init.sh --agent codex --profile product --list-keys > my.values
```

Fill in project fields and define two implementers with distinct responsibilities.
The installer supplies these defaults for Codex. You can override each field.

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

Install with `./init.sh --target /path/to/project --agent codex --profile product --values my.values`.
Use the `CODEX_AGENT_` prefix for the single `light` executor. Model and effort are independently optional.
See the [role field reference](placeholders.md#агенты) for details.

## Start working

Open the target project in a new session. Give the agent a task or ask it to
resume the active item marked `[>]`. In Codex, trust the project and approve
its hooks if you want them to run.

Setup preserves existing project instructions and plans. If the project already
has an `AGENTS.md` or `CLAUDE.md`, merge the relevant HARNESS instructions into it.

See [HARNESS.md](HARNESS.md) for terminal setup and [CUSTOMIZE.md](CUSTOMIZE.md)
for adapting an existing installation.
