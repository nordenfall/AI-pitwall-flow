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

## Start working

Open the target project in a new session. Give the agent a task or ask it to
resume the active item marked `[>]`. In Codex, trust the project and approve
its hooks if you want them to run.

Setup preserves existing project instructions and plans. If the project already
has an `AGENTS.md` or `CLAUDE.md`, merge the relevant HARNESS instructions into it.

See [HARNESS.md](HARNESS.md) for terminal setup and [CUSTOMIZE.md](CUSTOMIZE.md)
for adapting an existing installation.
