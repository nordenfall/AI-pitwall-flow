"""Plan project-independent skill copies and protect locally edited versions."""
from difflib import unified_diff
import hashlib
import json
import re
import stat

from installer_io import atomic_write, checked_path

CLIENT_DIRS = {'claude': '.claude', 'codex': '.agents'}
REGISTRY = '.harness/skills.json'
PROJECT_SETTINGS = '.harness/project.md'
VERSION = re.compile(r'\d+\.\d+\.\d+')
SKILL_NAME = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')


def load_versions(source):
    versions = json.loads((source / 'versions.json').read_text(encoding='utf-8'))
    if not isinstance(versions, dict) or not versions:
        raise ValueError('Invalid skill catalog')
    for name, version in versions.items():
        if not SKILL_NAME.fullmatch(name) or not isinstance(version, str) or not VERSION.fullmatch(version):
            raise ValueError(f'Invalid skill name or version for {name}')
    return versions


def read_registry(data):
    if data is None:
        return {'format': 1, 'clients': {}}
    registry = json.loads(data)
    if not isinstance(registry, dict) or registry.get('format') != 1:
        raise ValueError(f'Unsupported {REGISTRY} format')
    clients = registry.get('clients')
    if not isinstance(clients, dict) or not clients or clients.keys() - CLIENT_DIRS.keys():
        raise ValueError(f'Invalid clients in {REGISTRY}')
    for entries in clients.values():
        if not isinstance(entries, dict):
            raise ValueError(f'Invalid skill entries in {REGISTRY}')
        for name, record in entries.items():
            if (not SKILL_NAME.fullmatch(name) or not isinstance(record, dict)
                    or not VERSION.fullmatch(str(record.get('version')))
                    or not isinstance(record.get('sha256'), str)
                    or not re.fullmatch('[a-f0-9]{64}', record['sha256'])):
                raise ValueError(f'Invalid {name} entry in {REGISTRY}')
    return registry


def read_bytes(path):
    return path.read_bytes() if path.exists() else None


def write_checked(target, relative, before, content):
    path = checked_path(target, relative)
    if read_bytes(path) != before:
        raise ValueError(f'{relative} changed during installation. Retry.')
    mode = stat.S_IMODE(path.stat().st_mode) if before is not None else 0o644
    if not atomic_write(path, content, mode, replace=before is not None):
        raise ValueError(f'{relative} was created during installation. Retry.')


def show_diff(relative, local, incoming):
    def lines(data):
        return data.decode('utf-8', errors='replace').splitlines()
    before, after = lines(local), lines(incoming)
    if before == after:
        print('Only line endings or byte encoding differ.')
        return
    for line in unified_diff(before, after, f'local/{relative}', f'incoming/{relative}', lineterm=''):
        print(line)


class SkillPlan:
    """Validate the complete selection before writing any client files."""

    def __init__(self, target, source, versions, *, client=None, skill=None, update=False):
        self.target = target
        self.actions = []
        self.original = read_bytes(checked_path(target, REGISTRY))
        self.registry = read_registry(self.original)
        clients = self.registry['clients']
        selected = tuple(CLIENT_DIRS) if client == 'both' else (client,)
        if update:
            if not clients or not checked_path(target, PROJECT_SETTINGS).exists():
                raise ValueError('Missing modular HARNESS installation. Run normal setup first. '
                                 'See CUSTOMIZE.md for migration.')
            if client is None:
                selected = tuple(clients)
            if set(selected) - clients.keys():
                raise ValueError('Requested client is not installed. Add it with normal setup first.')

        self.legacy = []
        for agent in selected:
            directory = CLIENT_DIRS[agent]
            legacy = f'{directory}/skills/product-workflow/SKILL.md'
            if (target / legacy).is_file():
                self.legacy.append(legacy)
            entries = clients.setdefault(agent, {})
            for name in ([skill] if skill else sorted(versions)):
                incoming = (source / name / 'SKILL.md').read_bytes()
                if (not incoming.startswith(f'---\nname: {name}\n'.encode())
                        or re.search(rb'\{\{[A-Z0-9_]+\}\}', incoming)):
                    raise ValueError(f'{name}: expected a reusable skill with matching name')
                relative = f'{directory}/skills/{name}/SKILL.md'
                local = read_bytes(checked_path(target, relative))
                old = entries.get(name)
                new = {'version': versions[name], 'sha256': hashlib.sha256(incoming).hexdigest()}
                if local is None:
                    action = 'create'
                elif local == incoming:
                    action = 'unchanged' if old == new else 'register'
                elif not update:
                    action = 'kept existing'
                elif old and old['sha256'] == hashlib.sha256(local).hexdigest():
                    action = 'update'
                else:
                    action = 'conflict'
                self.actions.append((relative, action, local, incoming, old, new))
                # Never bless local edits as the next clean baseline.
                if action not in ('kept existing', 'conflict'):
                    entries[name] = new

    def apply(self, dry_run):
        conflicts = 0
        prefix = '[dry-run] ' if dry_run else ''
        for path in self.legacy:
            print(f'{prefix}Legacy skill preserved: {path}. Follow CUSTOMIZE.md before switching.')
        for relative, action, local, incoming, old, new in self.actions:
            version = new['version']
            if old and old['version'] != version:
                version = f"{old['version']} -> {version}"
            if action == 'conflict':
                conflicts += 1
                print(f'{prefix}conflict: {relative} ({version}). Kept local copy.')
                show_diff(relative, local, incoming)
                continue
            if not dry_run and action in ('create', 'update'):
                write_checked(self.target, relative, local, incoming)
            print(f'{prefix}{action}: {relative} ({version})')

        data = (json.dumps(self.registry, indent=2, sort_keys=True) + '\n').encode()
        if data != self.original:
            if not dry_run:
                write_checked(self.target, REGISTRY, self.original, data)
            print(f'{prefix}record versions: {REGISTRY}')
        if conflicts:
            raise ValueError(f'{conflicts} skill conflict(s). Review the diff and merge manually.')
