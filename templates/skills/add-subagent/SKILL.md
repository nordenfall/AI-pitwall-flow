---
name: add-subagent
description: Create a persistent project agent for Codex, Claude Code or both when the user requests a reusable role.
---

# Add a project agent

Preserve project instructions, plan and logs. Write concise English instructions.
Use the user's current conversation language for replies and reports unless overridden.
Keep the default dynamic. Main passes the current language on each assignment.

1. Work at the Git root or, outside Git, the project containing this skill.
   Read relevant `AGENTS.md` rules and role definitions only.
2. Establish purpose, trigger, write scope, output and client. Check `HARNESS_AGENT`
   in `.harness.values` or installed `.claude/` and `.codex/` integrations.
   Default to the sole client. If both exist, offer Claude Code, Codex or both.
   Suggest a short lowercase ASCII name with digits or hyphens if needed.
   Default to inherited model. Ask once for missing details only.
3. Check both filenames and `name` fields for collisions. Suggest another name
   on conflict. When porting a role, read the original and add only the missing
   definition. Copy the Indexed records rule from `AGENTS.md` into each new
   prompt. Match name, purpose and output across clients. Put the trigger
   in `description`.
4. Use the formats below. For read-only Claude roles start with `Read, Grep, Glob`.
   Add tools only as needed. In Codex specify write limits in `developer_instructions`.
   Session permissions still apply. Omit `model` unless explicitly selected.
5. If Codex protects the destination, request scoped write permission where
   available. If unavailable or denied, save validated TOML as an unused
   `add-subagent-<name>.toml` in the root. Report pending registration and give
   `cp -n -- <file> .codex/agents/<name>.toml` from the root, preceded by
   `mkdir -p .codex/agents` if missing.
6. Reread files. Check syntax, name, description and permissions. Report paths
   and an invocation example. Run the new agent only if explicitly requested.

## .claude/agents/test-reviewer.md

```markdown
---
name: test-reviewer
description: Check test coverage against acceptance criteria.
tools: Read, Grep, Glob
model: inherit
---

Read-only. Inspect changes and related tests. Report gaps with file and line in the conversation language supplied by Main.
```

## .codex/agents/test-reviewer.toml

```toml
name = "test-reviewer"
description = "Check test coverage against acceptance criteria."
developer_instructions = """
Read-only. Inspect changes and related tests. Report gaps with file and line in the conversation language supplied by Main.
"""
```
