"""Install the selected HARNESS templates into a project."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import subprocess
import sys

from installer_io import atomic_write, checked_path, install_lock
from skill_updates import CLIENT_DIRS, PROJECT_SETTINGS, SkillPlan, load_versions

ROOT = Path(__file__).resolve().parent
TEMPLATES = ROOT / 'templates'
PLACEHOLDER = re.compile(r'\{\{([A-Z0-9_]+)\}\}')
VALUE_LINE = re.compile(r'([A-Z][A-Z0-9_]*)=(.*)')
AGENT_NAME = re.compile(r'[a-zA-Z0-9_-]+')
CLIENTS = tuple(CLIENT_DIRS)

ROLE_SETTINGS = {
    'codex': {
        'DECIDER': ('gpt-6.3-astra', 'high'),
        'EXECUTOR_1': ('gpt-6.2-sol', 'high'),
        'EXECUTOR_2': ('gpt-6.2-sol', 'high'),
        'VERIFIER': ('gpt-6.2-sol', 'high'),
        'REVIEWER': ('gpt-6.3-astra', 'high'),
    },
    'claude': {
        'DECIDER': ('claude-opus-5-5', 'high'),
        'EXECUTOR_1': ('claude-sonnet-5-5', 'medium'),
        'EXECUTOR_2': ('claude-sonnet-5-5', 'medium'),
        'VERIFIER': ('claude-sonnet-5-5', 'medium'),
        'REVIEWER': ('claude-opus-5-5', 'high'),
    },
}
LEGACY_CLAUDE_MODELS = {
    'MODEL_HIGH': ('DECIDER', 'REVIEWER'),
    'MODEL_LOW': ('VERIFIER',),
    'EXECUTOR_1_MODEL': ('EXECUTOR_1',),
    'EXECUTOR_2_MODEL': ('EXECUTOR_2',),
}
REVIEW_ROLES = {
    'VERIFIER': 'Verify a specific risk against code and tests without edits.',
    'REVIEWER': 'Independently review high-risk changes or analyze conflicting evidence without edits.',
}
ROLE_DEFAULTS = {
    f'{client.upper()}_{role}_{setting}': value
    for client, roles in ROLE_SETTINGS.items()
    for role, (model, effort) in roles.items()
    for setting, value in (('MODEL', model), ('REASONING_EFFORT', effort))
}
DECISION_MODES = ('key', 'guided')
DEFAULTS = {**ROLE_DEFAULTS, 'DECISION_MODE': 'key'}

OPTIONAL = {
    'PROXY_COMMAND', 'PROXY_READ_SUBCOMMAND',
    'TEST_DEFAULT_ARGS', 'REPORT_LANG',
    *(f'EXECUTOR_{n}_{suffix}' for n in (1, 2)
      for suffix in ('EXTRA_STOP_TOPICS', 'BASH_EXTRA')),
    *ROLE_DEFAULTS,
}
ROLE_NAME_KEYS = {'DECIDER': 'DECIDER_AGENT'}
RESERVED_PROJECT_PATHS = {
    '.harness', '.harness.values', '.harness-values', '.codex', '.claude', '.agents',
    'AGENTS.md', 'CLAUDE.md', '.mcp.json',
}
PROJECT_FILES = (
    'AGENTS.md', PROJECT_SETTINGS, 'scripts/test.sh', 'scripts/lint.sh',
    'scripts/harness_bash_guard.py', 'scripts/check_harness_indexes.py',
)
CLIENT_FILES = {
    'claude': ('CLAUDE.md', '.mcp.json', '.claude/hooks/read_guard.py',
               '.claude/settings.json', '.claude/agents/README.md'),
    'codex': ('.codex/config.toml', '.codex/hooks.json'),
}
STATE_FILES = ('GOAL_FILE', 'TASKS_FILE', 'PROGRESS_FILE', 'DECISIONS_FILE')
ARCHIVE_FILES = ('TASKS_ARCHIVE_FILE', 'PROGRESS_ARCHIVE_FILE', 'DECISIONS_ARCHIVE_FILE')
STATE_FORMAT_KEYS = {
    'ACTIVE_SECTION', 'INDEX_SECTION', 'PITFALLS_SECTION',
    'PITFALLS_FULL_SECTION', 'DECISION_PREFIX', 'QUESTION_PREFIX',
}


def project_templates(agents):
    for path in PROJECT_FILES:
        yield path, TEMPLATES / 'project' / path
    for key in STATE_FILES:
        path = '{{' + key + '}}'
        yield path, TEMPLATES / 'project' / path
    for client in agents:
        for path in CLIENT_FILES[client]:
            yield path, TEMPLATES / 'agents' / client / path


def role_templates():
    roles = TEMPLATES / 'roles'
    executor = (roles / 'executor.md').read_text(encoding='utf-8')
    yield 'DECIDER', (roles / 'decider.md').read_text(encoding='utf-8')
    for number in (1, 2):
        prefix = f'EXECUTOR_{number}'
        yield prefix, executor.replace('{{EXECUTOR_1_', '{{' + prefix + '_')
    for prefix in REVIEW_ROLES:
        yield prefix, (roles / f'{prefix.lower()}.md').read_text(encoding='utf-8')


def read_values(path):
    entries = {}
    for number, line in enumerate(path.read_text(encoding='utf-8').split('\n'), 1):
        line = line.removesuffix('\r')
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        match = VALUE_LINE.fullmatch(line)
        if not match:
            raise ValueError(f'{path}:{number}: expected KEY=value')
        key, value = match.groups()
        entries[key] = value
    return entries


def read_json_values(path):
    entries = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(entries, dict) or any(
        not VALUE_LINE.fullmatch(f'{key}=') or not isinstance(value, str)
        for key, value in entries.items()
    ):
        raise ValueError(f'{path}: expected a JSON object with keys like PROJECT_NAME and string values')
    return entries


def value_from(entry, base):
    if entry.startswith('@'):
        return (base / entry[1:]).read_text(encoding='utf-8').rstrip('\n')
    return entry


def get_values(keys, saved, explicit, target, values_file, *, literal=False, defaults=None):
    defaults = defaults or {}
    values = {}
    for key in sorted(keys):
        if key in explicit:
            values[key] = (explicit[key].rstrip('\n') if literal
                           else value_from(explicit[key], values_file.parent))
            if not values[key].strip() and key not in OPTIONAL:
                raise ValueError(f'{values_file}: empty value for {key}')
            continue
        if key in saved:
            try:
                value = value_from(saved[key], target)
            except FileNotFoundError as error:
                print(f'Skipping saved {key}. Missing file: {error.filename}',
                      file=sys.stderr)
            else:
                if value.strip() or key in OPTIONAL:
                    values[key] = value
                    continue
        if key in defaults:
            values[key] = defaults[key]
            continue
        if key in OPTIONAL:
            values[key] = ''
            continue
        if not sys.stdin.isatty():
            raise ValueError(f'Missing {key}. Supply it with --values or --values-json.')
        while key not in values:
            entry = input(f'{key} (@file for multiline text): ')
            try:
                value = value_from(entry, Path.cwd())
            except OSError as error:
                print(error, file=sys.stderr)
                continue
            if value.strip():
                values[key] = value
            else:
                print('A value is required.', file=sys.stderr)
    return values


def quote(value):
    return json.dumps(value, ensure_ascii=False).replace(chr(127), r'\u007f')


def expand_legacy_models(entries):
    for old, roles in LEGACY_CLAUDE_MODELS.items():
        if old in entries:
            model = entries.pop(old)
            if model.strip():
                for role in roles:
                    entries.setdefault(f'CLAUDE_{role}_MODEL', model)


def render_role(prefix, body, values, agent):
    name_key = ROLE_NAME_KEYS.get(prefix, prefix + '_NAME')
    if prefix in REVIEW_ROLES:
        name = prefix.lower()
        description = REVIEW_ROLES[prefix]
    else:
        name = values[name_key]
        description = values[prefix + '_DESCRIPTION']
    if not AGENT_NAME.fullmatch(name):
        raise ValueError(f'{name_key}: use ASCII letters, digits, hyphens or underscores')
    key = f'{agent.upper()}_{prefix}'
    model = values[f'{key}_MODEL'].strip()
    effort = values[f'{key}_REASONING_EFFORT'].strip()
    if agent == 'claude':
        readonly = prefix == 'DECIDER' or prefix in REVIEW_ROLES
        tools = values['AGENT_TOOLS_READONLY' if readonly else prefix + '_TOOLS']
        # A JSON string is also a YAML double-quoted scalar.
        header = f'---\nname: {quote(name)}\ndescription: {quote(description)}\n'
        if model:
            header += f'model: {quote(model)}\n'
        if effort:
            if effort not in ('low', 'medium', 'high', 'xhigh', 'max'):
                raise ValueError(f'{key}_REASONING_EFFORT: unsupported effort {effort!r}')
            header += f'effort: {quote(effort)}\n'
        return f'.claude/agents/{name}.md', header + f'tools: {tools}\n---\n\n' + body
    header = f'name = {quote(name)}\ndescription = {quote(description)}\n'
    if model:
        header += f'model = {quote(model)}\n'
    if effort:
        header += f'model_reasoning_effort = {quote(effort)}\n'
    instructions = '\n'.join(quote(line)[1:-1] for line in body.split('\n'))
    return f'.codex/agents/{name}.toml', header + f'developer_instructions = """\n{instructions}"""\n'


def project_decision_mode(target):
    if target is None:
        return None
    settings = checked_path(target, PROJECT_SETTINGS)
    if not settings.exists():
        return None
    text = settings.read_text(encoding='utf-8')
    sections = re.split(r'^## Decision mode[ \t]*$', text, flags=re.M)
    if len(sections) == 1:
        return DEFAULTS['DECISION_MODE']  # Older projects have no mode section.
    section = sections[1].split('\n## ', 1)[0]
    modes = re.findall(r'^[ \t]*`?DECISION_MODE=([^`\n]*)`?[ \t]*$', section, re.M)
    if len(sections) != 2 or len(modes) != 1 or modes[0] not in DECISION_MODES:
        raise ValueError(f'{PROJECT_SETTINGS}: expected one DECISION_MODE set to key or guided')
    return modes[0]


def install(args, target, versions):
    saved_path = checked_path(target, '.harness.values') if target is not None else None
    saved = read_values(saved_path) if saved_path is not None and saved_path.exists() else {}
    # Old single-plan projects need a manual migration before installing new rules.
    if 'PLAN_FILE' in saved or saved.get('HARNESS_PROFILE') == 'light':
        raise ValueError('Combined plan detected. Follow the migration guide in CUSTOMIZE.md '
                         'before installing. No files changed.')
    if saved.get('HARNESS_PROFILE') not in (None, 'product'):
        raise ValueError('Unknown .harness.values format. Check the project settings.')
    saved_clients = saved.get('HARNESS_AGENT', 'claude' if 'TASKS_FILE' in saved else '')
    if saved_clients and saved_clients not in (*CLIENTS, 'both'):
        raise ValueError(f'unknown saved client: {saved_clients}')
    selected = args.agent or saved_clients or 'claude'
    agents = CLIENTS if selected == 'both' else (selected,)

    templates = [(name, source.read_text(encoding='utf-8'), stat.S_IMODE(source.stat().st_mode))
                 for name, source in project_templates(agents)]
    roles = list(role_templates())
    keys = {key for name, body, _ in templates for key in PLACEHOLDER.findall(name + '\n' + body)}
    for prefix, body in roles:
        keys.update(PLACEHOLDER.findall(body))
        if prefix not in REVIEW_ROLES:
            keys.update((ROLE_NAME_KEYS.get(prefix, prefix + '_NAME'), prefix + '_DESCRIPTION'))
        if 'claude' in agents:
            readonly = prefix == 'DECIDER' or prefix in REVIEW_ROLES
            keys.add('AGENT_TOOLS_READONLY' if readonly else prefix + '_TOOLS')
        for client in agents:
            key = f'{client.upper()}_{prefix}'
            keys.update((f'{key}_MODEL', f'{key}_REASONING_EFFORT'))
    if 'claude' in agents:
        expand_legacy_models(saved)
    installed_mode = project_decision_mode(target)
    if installed_mode:
        saved['DECISION_MODE'] = installed_mode
    if args.list_keys:
        for key in sorted(keys):
            value = saved.get(key, DEFAULTS[key]) if key in DEFAULTS else ''
            if key == 'DECISION_MODE' and args.decision_mode:
                value = args.decision_mode
            print(f'{key}={value}')
        return

    values_arg = args.values_json or args.values
    values_file = values_arg.resolve() if values_arg else None
    read_explicit = read_json_values if args.values_json else read_values
    explicit = read_explicit(values_file) if values_file else {}
    if args.decision_mode:
        explicit['DECISION_MODE'] = args.decision_mode
    if 'claude' in agents:
        expand_legacy_models(explicit)
    values = get_values(keys, saved, explicit, target, values_file,
                        literal=args.values is None,
                        defaults=DEFAULTS)
    decision_mode = values['DECISION_MODE']
    if decision_mode not in DECISION_MODES:
        raise ValueError('DECISION_MODE must be key or guided')
    if installed_mode and decision_mode != installed_mode:
        raise ValueError(f'Existing settings are preserved. Set `DECISION_MODE={decision_mode}` '
                         f'under ## Decision mode in {PROJECT_SETTINGS} before reinstalling.')

    for key in STATE_FILES + ARCHIVE_FILES:
        path = values[key]
        if path.split('/', 1)[0] in RESERVED_PROJECT_PATHS:
            raise ValueError(f'{key}: path reserved for HARNESS or client settings')
    for key in sorted(set(STATE_FILES + ARCHIVE_FILES) | (STATE_FORMAT_KEYS & values.keys())):
        if key not in saved or not saved[key]:
            continue
        try:
            previous = value_from(saved[key], target)
        except FileNotFoundError:
            continue
        if previous != values[key]:
            raise ValueError(f'{key}: project already uses {previous!r}. '
                             'To migrate, update records, instructions and .harness.values together.')

    # Leave the saved override blank so the language can change between turns.
    def substitute(text, *, json_string=False):
        def replace(match):
            value = values[match[1]]
            if match[1] == 'REPORT_LANG' and not value.strip():
                value = 'the current conversation language supplied by Main'
            return quote(value)[1:-1] if json_string else value

        return PLACEHOLDER.sub(replace, text)

    if re.search(r'\$\{RUNNER_ARGS\}|\$RUNNER_ARGS\b', values['TEST_INVOCATION']):
        legacy_script = TEMPLATES / 'legacy-test.sh'
        templates = [
            (name, legacy_script.read_text(encoding='utf-8') if name == 'scripts/test.sh' else body, mode)
            for name, body, mode in templates
        ]
    outputs = []
    for name, body, mode in templates:
        outputs.append((substitute(name), substitute(body, json_string=name.endswith('.json')), mode))
    for prefix, body in roles:
        for agent in agents:
            name, rendered = render_role(prefix, substitute(body), values, agent)
            outputs.append((name, rendered, 0o644))

    files = {}
    for name, body, mode in outputs:
        unresolved = PLACEHOLDER.search(name + '\n' + body)
        if unresolved:
            raise ValueError(f'{name}: unresolved placeholder {unresolved[0]}')
        path = checked_path(target, name)
        if path in files:
            raise ValueError(f'duplicate template destination: {name}')
        if name in ('.mcp.json', '.claude/settings.json', '.codex/hooks.json'):
            json.loads(body)
        elif name.startswith('scripts/') and name.endswith('.sh'):
            subprocess.run(['bash', '-n'], input=body, text=True, check=True)
        elif name.endswith('.py') and name.startswith(('scripts/', '.claude/')):
            compile(body, name, 'exec')
        files[path] = (body.encode('utf-8'), mode)
    # Reserve future archives without creating empty files or directories.
    destinations = set(files)
    for key in ARCHIVE_FILES:
        path = checked_path(target, values[key])
        if path in destinations:
            raise ValueError(f'{key}: path already in use: {values[key]}')
        destinations.add(path)
    for path in destinations:
        if destinations.intersection(path.parents):
            raise ValueError(f'{path.relative_to(target)}: parent directory conflicts with a template file')

    skills = SkillPlan(target, TEMPLATES / 'skills', versions, client=selected)
    entries = saved.copy()
    entries.pop('HARNESS_PROFILE', None)
    entries['HARNESS_AGENT'] = 'both' if saved_clients and saved_clients != selected else selected
    value_files = {}
    for key, value in values.items():
        if '\n' in value or '\r' in value or value.startswith('@'):
            content = value.encode('utf-8')
            digest = hashlib.sha256(content).hexdigest()[:16]
            name = f'.harness-values/{key}-{digest}.txt'
            value_files[checked_path(target, name)] = content
            entries[key] = '@' + name
        else:
            entries[key] = value

    if not args.dry_run:
        for path, content in value_files.items():
            if not path.exists():
                atomic_write(path, content, 0o600)
        # Save settings before copying templates. A retry uses the same
        # paths and can fill in any files missing after an interrupted install.
        metadata = '# HARNESS values saved by init.sh\n'
        metadata += ''.join(f'{key}={value}\n' for key, value in sorted(entries.items()))
        atomic_write(saved_path, metadata.encode('utf-8'), 0o600, replace=True)

    prefix = '[dry-run] ' if args.dry_run else ''
    print(f'{prefix}Clients: {", ".join(agents)}')
    print(f'{prefix}Decision mode: {decision_mode}')
    for path, (content, mode) in sorted(files.items()):
        if path.exists():
            action = 'unchanged' if path.read_bytes() == content else 'kept existing'
        elif args.dry_run:
            action = 'would create'
        else:
            action = 'created' if atomic_write(path, content, mode) else 'kept existing'
        print(f'{prefix}{action}: {path.relative_to(target)}')
    skills.apply(args.dry_run)


def main():
    parser = argparse.ArgumentParser(prog='./init.sh',
                                     description='Install HARNESS in a separate project')
    try:
        versions = load_versions(TEMPLATES / 'skills')
    except (OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')
    parser.add_argument('--target', type=Path, help='target directory')
    parser.add_argument('--agent', choices=(*CLIENTS, 'both'),
                        help='client selection (defaults to claude for new projects)')
    parser.add_argument('--decision-mode', choices=DECISION_MODES,
                        help='consult on key choices (default) or guide technical decisions')
    values_options = parser.add_mutually_exclusive_group()
    values_options.add_argument('--values', type=Path, help='file of KEY=value entries')
    values_options.add_argument('--values-json', type=Path, help='JSON file containing an object with string values')
    parser.add_argument('--dry-run', action='store_true', help='validate and preview without writing files')
    operation = parser.add_mutually_exclusive_group()
    operation.add_argument('--list-keys', action='store_true', help='print a values file template')
    operation.add_argument('--update-skills', action='store_true', help='update all installed skills')
    operation.add_argument('--update-skill', choices=sorted(versions), help='update a single skill')
    args = parser.parse_args()
    if args.target is None and not args.list_keys:
        parser.error('provide --target')
    target = args.target.resolve() if args.target else None
    if target is not None and (target == ROOT or ROOT in target.parents or target in ROOT.parents):
        parser.error('the target and HARNESS must be separate directories and neither may contain the other')
    updating = args.update_skills or args.update_skill is not None
    if updating and (args.values or args.values_json or args.decision_mode):
        parser.error('skill updates use installed settings. Omit --values, --values-json and --decision-mode.')
    if updating and not target.is_dir():
        parser.error('skill updates require an existing target')
    try:
        if target is None:
            install(args, None, versions)
        else:
            with install_lock(target, args.dry_run or args.list_keys):
                if updating:
                    plan = SkillPlan(target, TEMPLATES / 'skills', versions, update=True,
                                     client=args.agent, skill=args.update_skill)
                    plan.apply(args.dry_run)
                else:
                    install(args, target, versions)
    except (OSError, ValueError, SyntaxError, EOFError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
