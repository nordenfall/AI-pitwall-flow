"""Install the selected HARNESS templates into a project."""
import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
TEMPLATES = ROOT / 'templates'
PLACEHOLDER = re.compile(r'\{\{([A-Z0-9_]+)\}\}')
VALUE_LINE = re.compile(r'([A-Z][A-Z0-9_]*)=(.*)')
AGENT_NAME = re.compile(r'[a-zA-Z0-9_-]+')
CLIENTS = ('claude', 'codex')
CONTEXT7_URL = 'https://mcp.context7.com/mcp'
CONTEXT7_DEFAULTS = {
    'MCP_NOTE': 'Use Context7 for current library docs when available.',
    'DOCS_MCP': 'Context7',
}

PRODUCT_MODELS = {
    'DECIDER': 'gpt-6.3-astra',
    'EXECUTOR_1': 'gpt-6.2-sol',
    'EXECUTOR_2': 'gpt-6.2-sol',
    'VERIFIER': 'gpt-6.2-sol',
    'REVIEWER': 'gpt-6.3-astra',
}
REVIEW_ROLES = {
    'VERIFIER': ('MODEL_LOW', 'Verify a specific risk against code and tests without edits.'),
    'REVIEWER': ('MODEL_HIGH', 'Independently review high-risk changes or analyze conflicting evidence without edits.'),
}
PRODUCT_DEFAULTS = {
    f'CODEX_{role}_{setting}': value
    for role, model in PRODUCT_MODELS.items()
    for setting, value in (('MODEL', model), ('REASONING_EFFORT', 'high'))
}

OPTIONAL = {
    'PROXY_COMMAND', 'PROXY_READ_SUBCOMMAND',
    'TEST_DEFAULT_ARGS', 'REPORT_LANG',
    *(f'EXECUTOR_{n}_{suffix}' for n in (1, 2)
      for suffix in ('EXTRA_STOP_TOPICS', 'BASH_EXTRA')),
    *(f'CODEX_{role}_{setting}'
      for role in ('AGENT', *PRODUCT_MODELS)
      for setting in ('MODEL', 'REASONING_EFFORT')),
}
ROLE_NAME_KEYS = {'DECIDER': 'DECIDER_AGENT'}
RESERVED_PROJECT_PATHS = {
    '.harness.values', '.harness-values', '.codex', '.claude', '.agents',
    'AGENTS.md', 'CLAUDE.md', '.mcp.json',
}
COMMON_FILES = ('scripts/test.sh', 'scripts/lint.sh', 'scripts/harness_bash_guard.py')
ADD_SUBAGENT_SKILL = 'skills/add-subagent/SKILL.md'
PRODUCT_WORKFLOW_SKILL = 'skills/product-workflow/SKILL.md'
STATE_FILES = {
    'light': ('PLAN_FILE', 'DECISIONS_FILE'),
    'product': (
        'GOAL_FILE', 'TASKS_FILE', 'PROGRESS_FILE', 'DECISIONS_FILE',
        'TASKS_ARCHIVE_FILE', 'PROGRESS_ARCHIVE_FILE', 'DECISIONS_ARCHIVE_FILE',
    ),
}
STATE_FORMAT_KEYS = {
    'ACTIVE_SECTION', 'INDEX_SECTION', 'PITFALLS_SECTION',
    'PITFALLS_FULL_SECTION', 'LOG_SECTION', 'DECISION_PREFIX', 'QUESTION_PREFIX',
}


def project_templates(profile, agents):
    for path in COMMON_FILES:
        yield path, TEMPLATES / 'common' / path
    project = TEMPLATES / 'profiles' / profile / 'project'
    yield 'AGENTS.md', project / 'AGENTS.md'
    for key in STATE_FILES[profile]:
        path = '{{' + key + '}}'
        yield path, project / path
    if profile == 'product':
        path = 'scripts/check_harness_indexes.py'
        yield path, project / path
        for client in agents:
            directory = '.claude' if client == 'claude' else '.agents'
            yield f'{directory}/{PRODUCT_WORKFLOW_SKILL}', project.parent / PRODUCT_WORKFLOW_SKILL
    if 'claude' in agents:
        claude = TEMPLATES / 'agents/claude'
        yield f'.claude/{ADD_SUBAGENT_SKILL}', TEMPLATES / 'common' / ADD_SUBAGENT_SKILL
        for path in ('.mcp.json', '.claude/hooks/read_guard.py'):
            yield path, claude / 'common' / path
        for path in ('CLAUDE.md', '.claude/settings.json', '.claude/agents/README.md'):
            yield path, claude / profile / path
        if profile == 'product':
            path = '.claude/hooks/context_budget.py'
            yield path, claude / profile / path
    if 'codex' in agents:
        codex = TEMPLATES / 'agents/codex'
        yield f'.agents/{ADD_SUBAGENT_SKILL}', TEMPLATES / 'common' / ADD_SUBAGENT_SKILL
        yield '.codex/config.toml', codex / 'common/.codex/config.toml'
        yield '.codex/hooks.json', codex / profile / '.codex/hooks.json'


def role_templates(profile):
    roles = TEMPLATES / 'profiles' / profile / 'roles'
    executor = (roles / 'executor.md').read_text(encoding='utf-8')
    if profile == 'light':
        yield 'AGENT', executor
        return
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
            raise ValueError(f'{path}:{number}: ожидается KEY=значение')
        key, value = match.groups()
        entries[key] = value
    return entries


def read_json_values(path):
    entries = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(entries, dict) or any(
        not VALUE_LINE.fullmatch(f'{key}=') or not isinstance(value, str)
        for key, value in entries.items()
    ):
        raise ValueError(f'{path}: ожидается JSON-объект с ключами вида PROJECT_NAME и строковыми значениями')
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
                raise ValueError(f'{values_file}: пустое значение для {key}')
            continue
        if key in saved:
            try:
                value = value_from(saved[key], target)
            except FileNotFoundError as error:
                print(f'Пропущено сохранённое значение {key}: {error.filename} отсутствует',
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
            raise ValueError(f'нет значения для {key}. Передай его через --values.')
        while key not in values:
            entry = input(f'{key} (@файл для многострочного значения): ')
            try:
                value = value_from(entry, Path.cwd())
            except OSError as error:
                print(error, file=sys.stderr)
                continue
            if value.strip():
                values[key] = value
            else:
                print('Значение обязательно.', file=sys.stderr)
    return values


def quote(value):
    return json.dumps(value, ensure_ascii=False).replace(chr(127), r'\u007f')


def render_role(prefix, body, values, agent, *, context7=False):
    name_key = ROLE_NAME_KEYS.get(prefix, prefix + '_NAME')
    if prefix in REVIEW_ROLES:
        name = prefix.lower()
        tier, description = REVIEW_ROLES[prefix]
    else:
        name = values[name_key]
        description = values[prefix + '_DESCRIPTION']
        tier = 'MODEL_HIGH' if prefix == 'DECIDER' else prefix + '_MODEL'
    if not AGENT_NAME.fullmatch(name):
        raise ValueError(f'{name_key}: допустимы латинские буквы, цифры, дефис и подчёркивание')
    if agent == 'claude':
        model = values[tier]
        readonly = prefix == 'DECIDER' or prefix in REVIEW_ROLES
        tools = values['AGENT_TOOLS_READONLY' if readonly else prefix + '_TOOLS']
        if context7 and prefix != 'AGENT' and 'mcp__context7__*' not in tools:
            # The product roles explicitly use MCP to check library docs.
            tools = f'{tools}, mcp__context7__*'
        # A JSON string is also a YAML double-quoted scalar.
        front_matter = (
            f'---\nname: {quote(name)}\ndescription: {quote(description)}\n'
            f'model: {quote(model)}\ntools: {tools}\n---\n\n'
        )
        return f'.claude/agents/{name}.md', front_matter + body
    model = values['CODEX_' + prefix + '_MODEL']
    header = f'name = {quote(name)}\ndescription = {quote(description)}\n'
    if model.strip():
        header += f'model = {quote(model)}\n'
    effort = values[f'CODEX_{prefix}_REASONING_EFFORT'].strip()
    if effort:
        header += f'model_reasoning_effort = {quote(effort)}\n'
    instructions = '\n'.join(quote(line)[1:-1] for line in body.split('\n'))
    return f'.codex/agents/{name}.toml', header + f'developer_instructions = """\n{instructions}"""\n'


def checked_path(target, relative):
    parts = relative.split('/')
    if any(part in ('', '.', '..', '.git') for part in parts) or any(
        ord(char) < 32 for char in relative
    ):
        raise ValueError(f'недопустимый путь назначения: {relative!r}')
    path = target
    for index, part in enumerate(parts):
        path /= part
        if path.is_symlink():
            raise ValueError(f'символьная ссылка в пути назначения: {path}')
        if path.exists():
            expected = path.is_file() if index == len(parts) - 1 else path.is_dir()
            if not expected:
                raise ValueError(f'несовместимый путь назначения: {path}')
    return path


def context7_config(path, template, existing):
    text = existing.decode('utf-8') if existing is not None else template.decode('utf-8')
    if path.name == '.mcp.json':
        config = json.loads(text)
        if not isinstance(config, dict) or not isinstance(config.get('mcpServers', {}), dict):
            raise ValueError(f'{path}: ожидается объект mcpServers')
        servers = config.setdefault('mcpServers', {})
        if 'context7' in servers:
            return existing
        servers['context7'] = {'type': 'http', 'url': CONTEXT7_URL}
        return (json.dumps(config, ensure_ascii=False, indent=2) + '\n').encode('utf-8')

    separator = '' if not text or text.endswith('\n') else '\n'
    updated = f'{text}{separator}\n[mcp_servers.context7]\nurl = "{CONTEXT7_URL}"\n'
    # With a fresh file (or the original empty HARNESS template), appending a
    # TOML table is safe without a parser on Python 3.9–3.10.
    if any(line.strip() and not line.lstrip().startswith('#') for line in text.splitlines()):
        try:
            import tomllib
        except ImportError as error:
            raise ValueError(f'{path}: для добавления Context7 в существующий TOML '
                             'запусти установщик с Python 3.11 или новее') from error
        try:
            servers = tomllib.loads(text).get('mcp_servers', {})
        except ValueError as error:
            raise ValueError(f'{path}: некорректный TOML: {error}') from error
        if not isinstance(servers, dict):
            raise ValueError(f'{path}: ожидается таблица mcp_servers')
        if 'context7' in servers:
            return existing
        try:
            tomllib.loads(updated)
        except ValueError as error:
            raise ValueError(f'{path}: добавь context7 вручную в существующую таблицу '
                             'mcp_servers, сохранив остальные настройки') from error
    return updated.encode('utf-8')


def atomic_write(path, data, mode, *, replace=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temporary = Path(tmp.name)
        try:
            with tmp:
                tmp.write(data)
                os.fchmod(tmp.fileno(), mode)
            if replace:
                temporary.replace(path)
            else:
                try:
                    os.link(temporary, path)
                except FileExistsError:
                    return False
            return True
        finally:
            temporary.unlink(missing_ok=True)


@contextmanager
def install_lock(target, dry_run):
    if dry_run:
        yield
        return
    target.mkdir(parents=True, exist_ok=True)
    fd = os.open(target, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def install(args, target):
    saved_path = checked_path(target, '.harness.values') if target is not None else None
    saved = read_values(saved_path) if saved_path is not None and saved_path.exists() else {}
    legacy_profile = 'light' if 'PLAN_FILE' in saved else 'product' if 'TASKS_FILE' in saved else None
    installed_profile = saved.get('HARNESS_PROFILE', legacy_profile)
    profile = args.profile or installed_profile or 'product'
    if profile not in STATE_FILES:
        raise ValueError(f'неизвестный сохранённый профиль: {profile}')
    if installed_profile and installed_profile != profile:
        raise ValueError(f'проект использует профиль {installed_profile}. '
                         'Перенеси данные в новый формат вручную перед сменой профиля.')
    saved_clients = saved.get('HARNESS_AGENT', 'claude' if legacy_profile else '')
    if saved_clients and saved_clients not in (*CLIENTS, 'both'):
        raise ValueError(f'неизвестный сохранённый клиент: {saved_clients}')
    selected = args.agent or saved_clients or 'claude'
    agents = CLIENTS if selected == 'both' else (selected,)

    templates = [(name, source.read_text(encoding='utf-8'), stat.S_IMODE(source.stat().st_mode))
                 for name, source in project_templates(profile, agents)]
    roles = list(role_templates(profile))
    keys = {key for name, body, _ in templates for key in PLACEHOLDER.findall(name + '\n' + body)}
    for prefix, body in roles:
        keys.update(PLACEHOLDER.findall(body))
        if prefix not in REVIEW_ROLES:
            keys.update((ROLE_NAME_KEYS.get(prefix, prefix + '_NAME'), prefix + '_DESCRIPTION'))
        if 'claude' in agents:
            if prefix in REVIEW_ROLES:
                keys.update((REVIEW_ROLES[prefix][0], 'AGENT_TOOLS_READONLY'))
            elif prefix == 'DECIDER':
                keys.update(('MODEL_HIGH', 'AGENT_TOOLS_READONLY'))
            else:
                keys.update((prefix + '_MODEL', prefix + '_TOOLS'))
        if 'codex' in agents:
            keys.update((f'CODEX_{prefix}_MODEL', f'CODEX_{prefix}_REASONING_EFFORT'))
    if args.list_keys:
        for key in sorted(keys):
            value = saved.get(key, PRODUCT_DEFAULTS[key]) if key in PRODUCT_DEFAULTS else ''
            print(f'{key}={value}')
        return

    values_arg = args.values_json or args.values
    values_file = values_arg.resolve() if values_arg else None
    read_explicit = read_json_values if args.values_json else read_values
    explicit = read_explicit(values_file) if values_file else {}
    defaults = dict(PRODUCT_DEFAULTS) if profile == 'product' else {}
    if args.context7:
        defaults.update(CONTEXT7_DEFAULTS)
    values = get_values(keys, saved, explicit, target, values_file,
                        literal=args.values_json is not None,
                        defaults=defaults)

    for key in STATE_FILES[profile]:
        path = values[key]
        if path.split('/', 1)[0] in RESERVED_PROJECT_PATHS:
            raise ValueError(f'{key}: путь зарезервирован для настроек HARNESS или клиента')
    for key in sorted(set(STATE_FILES[profile]) | (STATE_FORMAT_KEYS & values.keys())):
        if key not in saved or not saved[key]:
            continue
        try:
            previous = value_from(saved[key], target)
        except FileNotFoundError:
            continue
        if previous != values[key]:
            raise ValueError(f'{key}: проект уже использует {previous!r}. '
                             'При миграции обнови файлы состояния, инструкции и .harness.values.')

    # Leave the saved override blank so the language can change between turns.
    def substitute(text, *, json_string=False):
        def replace(match):
            value = values[match[1]]
            if match[1] == 'REPORT_LANG' and not value.strip():
                value = 'the current conversation language supplied by Main'
            return quote(value)[1:-1] if json_string else value

        return PLACEHOLDER.sub(replace, text)

    if re.search(r'\$\{RUNNER_ARGS\}|\$RUNNER_ARGS\b', values['TEST_INVOCATION']):
        legacy_script = TEMPLATES / 'common/legacy-test.sh'
        templates = [
            (name, legacy_script.read_text(encoding='utf-8') if name == 'scripts/test.sh' else body, mode)
            for name, body, mode in templates
        ]
    outputs = []
    for name, body, mode in templates:
        outputs.append((substitute(name), substitute(body, json_string=name.endswith('.json')), mode))
    for prefix, body in roles:
        for agent in agents:
            name, rendered = render_role(prefix, substitute(body), values, agent,
                                         context7=args.context7)
            outputs.append((name, rendered, 0o644))

    files = {}
    for name, body, mode in outputs:
        unresolved = PLACEHOLDER.search(name + '\n' + body)
        if unresolved:
            raise ValueError(f'{name}: незаполненный плейсхолдер {unresolved[0]}')
        path = checked_path(target, name)
        if path in files:
            raise ValueError(f'два шаблона имеют одинаковый путь: {name}')
        if name in ('.mcp.json', '.claude/settings.json', '.codex/hooks.json'):
            json.loads(body)
        elif name.startswith('scripts/') and name.endswith('.sh'):
            subprocess.run(['bash', '-n'], input=body, text=True, check=True)
        elif name.endswith('.py') and name.startswith(('scripts/', '.claude/')):
            compile(body, name, 'exec')
        files[path] = (body.encode('utf-8'), mode)
    for path in files:
        if files.keys() & set(path.parents):
            raise ValueError(f'{path.relative_to(target)}: родительский каталог совпадает с файлом шаблона')

    mcp_updates = {}
    if args.context7:
        for relative in ('.mcp.json', '.codex/config.toml'):
            path = target / relative
            if path not in files:
                continue
            template, mode = files[path]
            existing = path.read_bytes() if path.exists() else None
            content = context7_config(path, template, existing)
            if existing is not None:
                mode = stat.S_IMODE(path.stat().st_mode)
                mcp_updates[path] = existing
            files[path] = (content, mode)

    entries = saved.copy()
    entries['HARNESS_PROFILE'] = profile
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
        # Reserve the profile before copying templates. A retry uses the same
        # paths and can fill in any files missing after an interrupted install.
        metadata = '# Значения подстановки, записаны init.sh\n'
        metadata += ''.join(f'{key}={value}\n' for key, value in sorted(entries.items()))
        atomic_write(saved_path, metadata.encode('utf-8'), 0o600, replace=True)

    prefix = '[dry-run] ' if args.dry_run else ''
    print(f'{prefix}Профиль {profile}, клиенты: {", ".join(agents)}')
    for path, (content, mode) in sorted(files.items()):
        if path in mcp_updates and content != mcp_updates[path]:
            action = 'будет добавлен Context7' if args.dry_run else 'добавлен Context7'
            if not args.dry_run:
                if path.read_bytes() != mcp_updates[path]:
                    raise ValueError(f'{path}: настройки изменились во время установки, повтори запуск')
                atomic_write(path, content, mode, replace=True)
        elif path.exists():
            action = 'совпадает' if path.read_bytes() == content else 'сохранён существующий'
        elif args.dry_run:
            action = 'будет создан'
        else:
            action = 'создан' if atomic_write(path, content, mode) else 'сохранён существующий'
        print(f'{prefix}{action}: {path.relative_to(target)}')


def main():
    parser = argparse.ArgumentParser(prog='./init.sh',
                                     description='Установка HARNESS в целевой репозиторий')
    parser.add_argument('--target', type=Path, help='целевой каталог')
    parser.add_argument('--agent', choices=(*CLIENTS, 'both'),
                        help='интеграция (для нового проекта по умолчанию claude)')
    parser.add_argument('--context7', action='store_true',
                        help='подключить проектный MCP Context7 для выбранных клиентов')
    parser.add_argument('--profile', choices=tuple(STATE_FILES),
                        help='профиль работы (для нового проекта по умолчанию product)')
    values_options = parser.add_mutually_exclusive_group()
    values_options.add_argument('--values', type=Path, help='файл KEY=значение')
    values_options.add_argument('--values-json', type=Path, help='JSON-объект со строковыми значениями')
    parser.add_argument('--dry-run', action='store_true', help='проверить и показать план без записи')
    parser.add_argument('--list-keys', action='store_true', help='вывести шаблон файла значений')
    args = parser.parse_args()
    if args.target is None and not args.list_keys:
        parser.error('укажи --target')
    target = args.target.resolve() if args.target else None
    if target is not None and (target == ROOT or ROOT in target.parents or target in ROOT.parents):
        parser.error('целевой каталог и HARNESS должны быть независимыми')
    try:
        if target is None:
            install(args, None)
        else:
            with install_lock(target, args.dry_run or args.list_keys):
                install(args, target)
    except (OSError, ValueError, SyntaxError, EOFError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
