#!/usr/bin/env python3
"""Block full dumps of large files in Claude Code and Codex."""
import json, os, re, shlex, sys

LIMIT = {{BIG_FILE_LIMIT_KB}} * 1024
DUMP = {{DUMP_COMMANDS}}
SKIP_EXT = {{SKIP_EXT_BASH}}
# Optional proxy for file reads. Leave both values empty to disable it.
PROXY_CMD = "{{PROXY_COMMAND}}"
PROXY_READ_SUBCOMMAND = "{{PROXY_READ_SUBCOMMAND}}"
HEREDOC = re.compile(r"<<-?\s*['\"]?([A-Za-z_][A-Za-z0-9_]*)['\"]?")


def strip_heredocs(cmd):
    """Skip commands embedded in heredoc data."""
    out, lines, i = [], cmd.split('\n'), 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        m = HEREDOC.search(line)
        i += 1
        if m:
            delim = m.group(1)
            while i < len(lines) and lines[i].strip() != delim:
                i += 1
            i += 1
    return '\n'.join(out)


def statements(cmd):
    for part in re.split(r';|&&|\|\||\n', cmd):
        part = part.strip()
        if part:
            yield part


def offenders(stmt, cwd):
    # Allow piped or redirected output.
    if '|' in stmt or '>' in stmt:
        return []
    try:
        tok = shlex.split(stmt)
    except ValueError:
        return []
    if not tok:
        return []
    name = os.path.basename(tok[0])
    args = tok[1:]
    if PROXY_CMD and name == PROXY_CMD and args[:1] == [PROXY_READ_SUBCOMMAND]:
        args = args[1:]
    elif name == 'tail' and not re.search(r'-n\s*\+', stmt):
        return []  # tail is bounded by default.
    elif name == 'tail':
        pass
    elif name not in DUMP:
        return []
    bad = []
    for a in args:
        if a.startswith('-'):
            continue
        p = a if os.path.isabs(a) else os.path.join(cwd, a)
        if os.path.splitext(p)[1].lower() in SKIP_EXT:
            continue
        try:
            size = os.path.getsize(p)
        except OSError:
            continue
        if size > LIMIT:
            bad.append((a, size))
    return bad


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    if not isinstance(data, dict) or data.get('tool_name') != 'Bash':
        return
    tool_input = data.get('tool_input')
    if not isinstance(tool_input, dict) or not isinstance(tool_input.get('command'), str):
        return
    cmd = tool_input['command']
    cwd = data.get('cwd') or os.getcwd()
    if workdir := tool_input.get('workdir'):
        cwd = os.path.join(cwd, workdir)
    bad = []
    for stmt in statements(strip_heredocs(cmd)):
        bad += offenders(stmt, cwd)
    if not bad:
        return
    name, size = bad[0]
    extra = f' (+{len(bad) - 1} more)' if len(bad) > 1 else ''
    reason = (f'{name} ({(size + 1023) // 1024} KB){extra} exceeds {LIMIT // 1024} KB. '
              'Use grep or sed -n to read a range.')
    print(json.dumps({'hookSpecificOutput': {
        'hookEventName': 'PreToolUse',
        'permissionDecision': 'deny',
        'permissionDecisionReason': reason}}, ensure_ascii=False))


main()
