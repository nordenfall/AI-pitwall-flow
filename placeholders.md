# Installer field reference

Run `./init.sh --agent both --list-keys` for the full list, or select `codex`
or `claude` for one client. See the [setup guide](CUSTOMIZE.md#prepare-the-values)
for file formats and command examples. In the tables, `N` expands to `1` and
`2`. Provide both sets of implementer values.

Values are required unless marked optional or supplied by saved settings or
defaults. Keep internal instructions in English. Use the conversation language
for new records and preserve existing labels, headings, paths and quoted data.
Examples below illustrate field syntax. Adapt them to the project.

The [project settings template](templates/project/.harness/project.md)
receives the routing and reference tables, record paths, headings and role
names. Installed skills are identical across projects. The
[skill version catalog](templates/skills/versions.json) has no installer fields.

## Project

| Field | What to supply | Example |
| --- | --- | --- |
| `PROJECT_NAME` | Project name | `acme-billing` |
| `DECISION_MODE` | Project consultation policy, `key` (default) or `guided` | `guided` |
| `PROJECT_CONTEXT` | Short summary shared by Main and all roles | Billing API and account dashboard |
| `PROD_ENVIRONMENT` | Actual deployment environment, including any live data or constraints | Local prototype with synthetic data |
| `STACK` | One-line description of the approved stack | Python, Django, SQLite |
| `STACK_DECISION_ID` | ID of the decision that records the stack | `D-001` |
| `DOCS_DIR` | Documentation directory, read-only for implementers | `docs` |
| `MCP_NOTE` | Brief description of existing MCP connections | No project MCP servers configured. |
| `DOCS_MCP` | Source for current library and API documentation | official library documentation |
| `REFERENCE_DOCS_TABLE` | Table of project references and when to consult them | Read `docs/api.md` for external contracts. |
| `HEAVY_DOCS_RULE` | How to select ranges in large references | Search for the endpoint and read its section. |

## Records and headings

Use unique paths relative to the target. Archive paths are reserved at
installation. Main creates each archive on its first entry. A section field is
the complete Markdown heading, including the two hash signs and space.

| Field | Purpose | Example |
| --- | --- | --- |
| `GOAL_FILE` | Scope and acceptance criteria | `docs/goals.md` |
| `TASKS_FILE` | Active plan, checkpoints and backlog | `TASKS.md` |
| `TASKS_ARCHIVE_FILE` | Expanded plans for closed epics | `docs/tasks-archive.md` |
| `PROGRESS_FILE` | Verified outcomes and pitfall index | `PROGRESS.md` |
| `PROGRESS_ARCHIVE_FILE` | Older epics and full pitfall accounts | `docs/progress-archive.md` |
| `DECISIONS_FILE` | Decision index and current bodies | `DECISIONS.md` |
| `DECISIONS_ARCHIVE_FILE` | Full decisions before shortening | `docs/decisions-archive.md` |
| `ACTIVE_SECTION` | Active work in tasks | `## Active` |
| `INDEX_SECTION` | Decision index | `## Index` |
| `PITFALLS_SECTION` | Pitfall summaries in progress | `## Pitfalls` |
| `PITFALLS_FULL_SECTION` | Full accounts in the progress archive | `## Pitfall details` |
| `DECISION_PREFIX` | Prefix before the digits of each decision ID | `D-` |
| `QUESTION_PREFIX` | Prefix for open question IDs | `Q` |
| `SUBTASK_ID_EXAMPLE` | Sample subtask ID for the task template | `B3.1` |
| `COMMENT_MAX_LINES` | Maximum length of a rationale comment | `2` |
| `REPORT_LANG` | Optional override for subagent reports only | Leave empty to follow the conversation. |

## Commands

The installer inserts invocation fields into Bash scripts. Use trusted command
text and preserve the runner's exit status. The test command receives explicit
arguments or the configured defaults. Older `TEST_INVOCATION` values using
`${RUNNER_ARGS}` select the legacy wrapper. Use `"$@"` for new projects.

| Field | Purpose | Example |
| --- | --- | --- |
| `TEST_INVOCATION` | Test runner and argument forwarding | `uv run pytest "$@"` |
| `TEST_DEFAULT_ARGS` | Optional arguments for a full run | `-q` |
| `LINT_CHECK_INVOCATION` | Check without editing | `uv run ruff check .` |
| `LINT_FIX_INVOCATION` | Apply fixes for `./scripts/lint.sh --fix` | `uv run ruff check --fix .` |
| `RUN_ENV` | Local environment startup command for evaluating options | `docker compose up` |
| `BASH_ALLOWED` | Commands permitted by the role instructions | Project checks, version queries and file searches |
| `BASH_FORBIDDEN` | Commands to leave to Main | Dependency installation, migrations and deletion |

## Hooks

The Python fields below are inserted as expressions. Use quoted strings inside
sets and lowercase extensions including the leading dot.

| Field | Purpose | Example |
| --- | --- | --- |
| `HOOK_RUNNER` | Command that launches Python hooks | `python3` |
| `BIG_FILE_LIMIT_KB` | Size threshold in units of 1024 bytes | `50` |
| `DUMP_COMMANDS` | Python set of commands that print whole files | `{'cat', 'less', 'more'}` |
| `SKIP_EXT_BASH` | Python set of extensions excluded from the Bash guard | `{'.png', '.pdf', '.zip'}` |
| `SKIP_EXT_READ` | Claude Code only. Extensions excluded from the Read guard | `{'.png', '.jpg', '.pdf'}` |
| `PROXY_COMMAND` | Optional name of a file-reading proxy | `rtk` |
| `PROXY_READ_SUBCOMMAND` | Optional read subcommand of that proxy | `read` |

Leave both proxy fields empty when no proxy is in use.

## Agent roles

The installer renders a decider, two implementers and the read-only
`verifier` and `reviewer`. Use unique names made of ASCII letters, digits,
hyphens and underscores. The last two names are reserved. The
[workflow](WORKFLOW.md#select-one-review-route) defines when to request each role.

| Field | What to supply |
| --- | --- |
| `AGENT_ROUTING_TABLE` | A table mapping situations to Main or a specific role, including the two review routes |
| `STOP_TOPICS` | Topics excluded from recommendations and designs |
| `DECIDER_AGENT` | Decider name and filename stem, such as `solution-architect` |
| `DECIDER_DESCRIPTION` | Trigger for architecture and technical comparisons |
| `DECIDER_OPEN_CHOICES` | Known open choices at setup. Later discoveries can also require consultation. |
| `DECIDER_INPUT_FALLBACK` | Where to look for missing constraints or requirements |
| `EXECUTOR_N_NAME` | Implementer name and filename stem, such as `api-developer` |
| `EXECUTOR_N_DESCRIPTION` | Specific trigger, such as implementing approved HTTP routes |
| `EXECUTOR_N_ROLE_LINE` | Opening instruction identifying the role and boundaries |
| `EXECUTOR_N_SCOPE` | Owned component or responsibility |
| `EXECUTOR_N_INPUT_FALLBACK` | Missing input and its source, such as an API contract in `openapi.yaml` |
| `EXECUTOR_N_STACK` | Relevant stack excerpt from the accepted decision |
| `EXECUTOR_N_DUTIES` | Expected steps and checks for that component |
| `EXECUTOR_N_IRREVERSIBLE` | Actions to propose only, such as rewriting applied migrations |
| `EXECUTOR_N_WRITE_ALLOWED` | Specific writable paths, including relevant tests |
| `EXECUTOR_N_EXTRA_STOP_TOPICS` | Optional exclusions specific to this implementer |
| `EXECUTOR_N_BASH_EXTRA` | Optional additional command rules for this implementer |

### Codex

Each model and effort field is independent. Omitting a field uses the saved
value or the default below. An explicit blank leaves that setting out of the
role TOML so the client can choose. Main's model is selected in the session.

| Model field | Default model | Effort field | Default effort |
| --- | --- | --- | --- |
| `CODEX_DECIDER_MODEL` | `gpt-6.3-astra` | `CODEX_DECIDER_REASONING_EFFORT` | `high` |
| `CODEX_EXECUTOR_N_MODEL` | `gpt-6.2-sol` | `CODEX_EXECUTOR_N_REASONING_EFFORT` | `high` |
| `CODEX_VERIFIER_MODEL` | `gpt-6.2-sol` | `CODEX_VERIFIER_REASONING_EFFORT` | `high` |
| `CODEX_REVIEWER_MODEL` | `gpt-6.3-astra` | `CODEX_REVIEWER_REASONING_EFFORT` | `high` |

### Claude Code

Each field uses the explicit value, then the saved value, then the default.
An explicit blank omits that field from the role's YAML front matter.
Use `inherit` for the session model. Main stays under session control.

| Model field | Default model | Effort field | Default effort |
| --- | --- | --- | --- |
| `CLAUDE_DECIDER_MODEL` | `claude-opus-5-5` | `CLAUDE_DECIDER_REASONING_EFFORT` | `high` |
| `CLAUDE_EXECUTOR_N_MODEL` | `claude-sonnet-5-5` | `CLAUDE_EXECUTOR_N_REASONING_EFFORT` | `medium` |
| `CLAUDE_VERIFIER_MODEL` | `claude-sonnet-5-5` | `CLAUDE_VERIFIER_REASONING_EFFORT` | `medium` |
| `CLAUDE_REVIEWER_MODEL` | `claude-opus-5-5` | `CLAUDE_REVIEWER_REASONING_EFFORT` | `high` |

The installer writes `model` and `effort`. Choose an effort supported by
the selected model from `low`, `medium`, `high`, `xhigh` or `max`.
In legacy files, `MODEL_HIGH` supplies the decider and reviewer models,
`MODEL_LOW` the verifier, and `EXECUTOR_N_MODEL` each implementer.
Role-specific keys take precedence within the same file.
Reinstallation saves the new keys and preserves existing role files.

| Field | What to supply |
| --- | --- |
| `AGENT_TOOLS_READONLY` | Tools available to the decider, verifier and reviewer, such as `Read, Grep, Glob` |
| `EXECUTOR_N_TOOLS` | Comma-separated tool list for the implementer |
| `AGENT_OWNERSHIP_TABLE` | Role, responsibilities, write authority and model for the agent directory guide |
| `MODEL_ASSIGNMENT_RATIONALE` | Why these models fit the roles |
