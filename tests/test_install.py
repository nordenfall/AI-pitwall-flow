import concurrent.futures
import hashlib
import json
import shutil
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
INIT = ROOT / 'init.sh'
SKILLS = {'planning', 'delegation', 'verification', 'debugging', 'project-memory', 'add-subagent'}
CLIENT_DIRS = {'claude': '.claude', 'codex': '.agents'}
DECISION = '\n## D-001  Решение\nТекст решения.\n'
VALUES = {
    'ACTIVE_SECTION': '## Сейчас',
    'EXECUTOR_TOOLS': 'Read, Grep, Glob, Bash, Edit, Write',
    'AGENT_TOOLS_READONLY': 'Read, Grep, Glob',
    'BIG_FILE_LIMIT_KB': '1',
    'COMMENT_MAX_LINES': '2',
    'DECIDER_AGENT': 'architect',
    'DECISION_PREFIX': 'D-',
    'DECISIONS_ARCHIVE_FILE': 'docs/decisions-archive.md',
    'DECISIONS_FILE': 'DECISIONS.md',
    'DOCS_DIR': 'docs',
    'DUMP_COMMANDS': "{'cat', 'less'}",
    'GOAL_FILE': 'docs/goals.md',
    'HOOK_RUNNER': 'python3',
    'INDEX_SECTION': '## Индекс',
    'LINT_CHECK_INVOCATION': 'true',
    'LINT_FIX_INVOCATION': 'true',
    'PITFALLS_FULL_SECTION': '## Разборы',
    'PITFALLS_SECTION': '## Грабли',
    'PROGRESS_ARCHIVE_FILE': 'docs/progress-archive.md',
    'PROGRESS_FILE': 'PROGRESS.md',
    'PROJECT_CONTEXT': '@context.txt',
    'PROJECT_NAME': 'Проверка HARNESS',
    'QUESTION_PREFIX': 'Q',
    'SKIP_EXT_BASH': "{'.png'}",
    'SKIP_EXT_READ': "{'.png'}",
    'STACK': 'Python',
    'SUBTASK_ID_EXAMPLE': 'B3.1',
    'TASKS_ARCHIVE_FILE': 'docs/tasks-archive.md',
    'TASKS_FILE': 'TASKS.md',
    'TEST_DEFAULT_ARGS': '-q',
    'TEST_INVOCATION': """python3 -c 'import json, sys; print(json.dumps(sys.argv[1:]))' "$@" """.rstrip(),
}
CONTEXT = 'Проект с "кавычками" и \\ обратной чертой.\nВторая строка.'


def invoke(*args, check=True, **kwargs):
    return subprocess.run(args, text=True, capture_output=True, check=check, **kwargs)


def make_values(folder, agent, **overrides):
    keys = invoke(INIT, '--agent', agent, '--list-keys').stdout.splitlines()
    entries = {}
    for entry in keys:
        key, default = entry.split('=', 1)
        if match := re.fullmatch(r'EXECUTOR_([12])_(NAME|TOOLS)', key):
            number, field = match.groups()
            entries[key] = f'executor-{number}' if field == 'NAME' else VALUES['EXECUTOR_' + field]
        elif key.endswith('_DESCRIPTION'):
            entries[key] = 'Проверка: описание с "кавычками" и #'
        elif key.startswith(('CODEX_', 'CLAUDE_')) or key == 'DECISION_MODE':
            entries[key] = default
        else:
            entries[key] = VALUES.get(key, 'Описание для ' + key)
    entries.update(overrides)
    (folder / 'context.txt').write_text(CONTEXT + '\n', encoding='utf-8')
    values = folder / 'project.values'
    values.write_text(''.join(f'{key}={value}\n' for key, value in entries.items()), encoding='utf-8')
    return values


class InstallTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='harness-test-')
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)

    def install(self, target, agent, values=None, *extra, check=True):
        args = [INIT, '--target', target, '--agent', agent]
        if values:
            args.extend(('--values', values))
        return invoke(*args, *extra, check=check)

    def test_install_matrix(self):
        for agent in ('claude', 'codex', 'both'):
            with self.subTest(agent=agent):
                values = make_values(self.base, agent)
                target = self.base / agent
                dry = self.install(target, agent, values, '--dry-run')
                self.assertFalse(target.exists())
                self.assertIn('would create: AGENTS.md', dry.stdout)
                self.install(target, agent, values)
                self.assertTrue((target / 'AGENTS.md').is_file())
                self.assertFalse((target / 'PLAN.md').exists())
                self.assertIn('\n## Сейчас\n', (target / 'TASKS.md').read_text())
                for key in ('TASKS_ARCHIVE_FILE', 'PROGRESS_ARCHIVE_FILE', 'DECISIONS_ARCHIVE_FILE'):
                    self.assertFalse((target / VALUES[key]).exists())
                self.assertNotIn('HARNESS_PROFILE', (target / '.harness.values').read_text())
                invoke(sys.executable, target / 'scripts/check_harness_indexes.py')
                self.assertEqual((target / '.claude').exists(), agent in ('claude', 'both'))
                self.assertEqual((target / '.codex').exists(), agent in ('codex', 'both'))
                if agent != 'codex':
                    self.assertEqual(json.loads((target / '.mcp.json').read_text())['mcpServers'], {})
                if agent != 'claude':
                    self.assertNotIn('mcp_servers', tomllib.loads((target / '.codex/config.toml').read_text()))
                registry = json.loads((target / '.harness/skills.json').read_text())['clients']
                main = (target / 'AGENTS.md').read_text()
                self.assertNotIn('setup-harness', main)
                rules = main.split('## Required skill triggers\n', 1)[1].split('\n## ', 1)[0]
                self.assertIn('must load and follow', rules)
                triggers = re.findall(r'^\| `([a-z-]+)` \| ([^|\n]+) \| ([^|\n]+) \|$', rules, re.M)
                self.assertCountEqual([name for name, _, _ in triggers], SKILLS)
                for name, condition, action in triggers:
                    self.assertTrue(condition.strip() and action.strip(), name)
                settings = (target / '.harness/project.md').read_text()
                self.assertIn('TASKS.md', settings)
                self.assertIn('Описание для AGENT_ROUTING_TABLE', settings)
                self.assertNotIn('{{', settings)
                for client, folder in CLIENT_DIRS.items():
                    installed = target / folder / 'skills'
                    if agent not in (client, 'both'):
                        self.assertNotIn(client, registry)
                        self.assertFalse(installed.exists())
                        continue
                    self.assertEqual({p.name for p in installed.iterdir()}, SKILLS)
                    self.assertEqual(set(registry[client]), SKILLS)
                    for name in SKILLS:
                        body = (installed / name / 'SKILL.md').read_bytes()
                        self.assertEqual(body, (ROOT / 'templates/skills' / name / 'SKILL.md').read_bytes())
                        self.assertEqual(hashlib.sha256(body).hexdigest(), registry[client][name]['sha256'])
                if agent != 'codex':
                    self.assertTrue((target / 'CLAUDE.md').read_text().startswith('@AGENTS.md\n'))
                    hook = json.loads((target / '.claude/settings.json').read_text())['hooks']
                    self.assertEqual(set(hook), {'PreToolUse', 'Stop'})
                    self.assertEqual({p.name for p in (target / '.claude/hooks').glob('*.py')},
                                     {'read_guard.py'})
                    self.assertEqual(len(list((target / '.claude/agents').glob('*.md'))) - 1,
                                     5)
                if agent != 'claude':
                    hook = json.loads((target / '.codex/hooks.json').read_text())['hooks']
                    self.assertEqual(list(hook), ['PreToolUse', 'Stop'])
                    roles = [tomllib.loads(path.read_text()) for path in
                             (target / '.codex/agents').glob('*.toml')]
                    self.assertEqual(len(roles), 5)
                    self.assertTrue(all(CONTEXT in role['developer_instructions'] for role in roles))
                    models = {r['name']: r['model'] for r in roles}
                    self.assertEqual(models, {
                        'architect': 'gpt-6.3-astra', 'reviewer': 'gpt-6.3-astra',
                        'executor-1': 'gpt-6.2-sol', 'executor-2': 'gpt-6.2-sol',
                        'verifier': 'gpt-6.2-sol',
                    })
                    self.assertTrue(all(r['model_reasoning_effort'] == 'high' for r in roles))
                self.assertFalse((target / 'HARNESS.md').exists())
                self.assertFalse((target / 'templates').exists())
                self.assertEqual(json.loads(invoke(target / 'scripts/test.sh').stdout), ['-q'])
                args = invoke(target / 'scripts/test.sh', '-k', 'api and auth')
                self.assertEqual(json.loads(args.stdout), ['-k', 'api and auth'])
                invoke(INIT, '--target', target)
                self.assertEqual((target / '.claude').exists(), agent in ('claude', 'both'))
                self.assertEqual((target / '.codex').exists(), agent in ('codex', 'both'))

    def test_decision_mode_shared_across_clients(self):
        for agent in ('codex', 'claude', 'both'):
            target = self.base / agent
            values = make_values(self.base, agent, DECISION_MODE='guided')
            self.install(target, agent, values)
            self.assertIn('DECISION_MODE=guided', (target / '.harness/project.md').read_text())
            self.assertIn('DECISION_MODE=guided', (target / '.harness.values').read_text())
            self.assertIn('DECISION_MODE=guided', invoke(INIT, '--target', target, '--list-keys').stdout)
            main = (target / 'AGENTS.md').read_text()
            self.assertIn('DECISION_MODE', main)
            self.assertIn('explicit approval', ' '.join(main.split()))
            guided = ' '.join(main.split('## Guided walkthroughs', 1)[-1].split('## ', 1)[0].split())
            for rule in ('each verified component', 'main thread', 'path:line',
                         'explicit go-ahead', 'Silence', 'checkpoint'):
                self.assertIn(rule, guided)
            self.assertIn('awaiting continuation', (target / 'TASKS.md').read_text())
            for client, directory in CLIENT_DIRS.items():
                if agent in (client, 'both'):
                    skills = target / directory / 'skills'
                    for skill, term in [('planning', 'independently testable'),
                                        ('delegation', 'current component only'),
                                        ('verification', 'main thread')]:
                        body = (skills / skill / 'SKILL.md').read_text()
                        self.assertIn(term, ' '.join(body.split()))
            for name in ('architect', 'executor-1', 'executor-2'):
                prompts = []
                if agent != 'codex':
                    prompts.append((target / f'.claude/agents/{name}.md').read_text())
                if agent != 'claude':
                    role = tomllib.loads((target / f'.codex/agents/{name}.toml').read_text())
                    prompts.append(role['developer_instructions'])
                for prompt in prompts:
                    self.assertIn('`guided`', prompt)
                    self.assertIn('`key`', prompt)
                    self.assertNotIn('DECISION_MODE=guided', prompt)
                    if name.startswith('executor-'):
                        self.assertIn('Stop at the component boundary', ' '.join(prompt.split()))
            before = (target / '.harness/project.md').read_bytes()
            invoke(INIT, '--target', target, '--update-skills')
            self.assertEqual(before, (target / '.harness/project.md').read_bytes())

    def test_guided_epic_plan_in_custom_task_file(self):
        target = self.base / 'guided-epic'
        values = make_values(self.base, 'both', DECISION_MODE='guided',
                             TASKS_FILE='docs/plan.md', ACTIVE_SECTION='## В работе',
                             SUBTASK_ID_EXAMPLE='A7.2')
        self.install(target, 'both', values)
        main = ' '.join((target / 'AGENTS.md').read_text().split())
        self.assertIn('For `guided` epics only', main)
        self.assertIn('group subtasks in `docs/plan.md`', main)
        self.assertIn('before implementing or assigning any component', main)
        tasks = (target / 'docs/plan.md').read_text()
        header, active = tasks.split('\n## В работе\n', 1)
        self.assertIn('Plan: proposed', header)
        self.assertIn('`approved`', header)
        self.assertIn('#### C1', header)
        self.assertIn('- [ ] A7.2', header)
        self.assertIn('Walkthrough', header)
        self.assertNotIn('#### C1', active)
        for directory in CLIENT_DIRS.values():
            skills = target / directory / 'skills'
            planning = ' '.join((skills / 'planning/SKILL.md').read_text().split())
            self.assertIn('one learning objective', planning)
            self.assertIn('explicit approval', planning)
            self.assertIn('main thread', planning)
            delegation = ' '.join((skills / 'delegation/SKILL.md').read_text().split())
            self.assertIn('approved epic plan', delegation)

    def test_decision_mode_default_and_project_override(self):
        values = make_values(self.base, 'codex')
        self.assertIn('DECISION_MODE=key\n', values.read_text())
        values.write_text(values.read_text().replace('DECISION_MODE=key\n', ''))
        target = self.base / 'mode'
        self.install(target, 'codex', values)
        settings = target / '.harness/project.md'
        self.assertIn('DECISION_MODE=key', settings.read_text())
        settings.write_text(settings.read_text().replace('DECISION_MODE=key', 'DECISION_MODE=guided'))
        snapshot = settings.read_bytes()
        self.assertIn('DECISION_MODE=guided', invoke(INIT, '--target', target, '--list-keys').stdout)
        invoke(INIT, '--target', target)
        self.assertEqual(settings.read_bytes(), snapshot)
        self.assertIn('DECISION_MODE=guided', (target / '.harness.values').read_text())
        blocked = invoke(INIT, '--target', target, '--decision-mode', 'key', check=False)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn('.harness/project.md', blocked.stderr)
        self.assertEqual(settings.read_bytes(), snapshot)
        self.assertIn('DECISION_MODE=guided', (target / '.harness.values').read_text())

    def test_decision_mode_cli_precedence_and_preview(self):
        values = make_values(self.base, 'both')
        target = self.base / 'choice'
        args = ('--decision-mode', 'guided')
        result = self.install(target, 'both', values, *args, '--dry-run')
        self.assertIn('Decision mode: guided', result.stdout)
        self.assertFalse(target.exists())
        self.install(target, 'both', values, *args)
        settings = target / '.harness/project.md'
        self.assertIn('DECISION_MODE=guided', settings.read_text())
        self.assertEqual(invoke(INIT, '--target', target, '--update-skills',
                                *args, check=False).returncode, 2)
        settings.write_text(settings.read_text().replace('DECISION_MODE=guided', 'DECISION_MODE=wrong'))
        self.assertNotEqual(invoke(INIT, '--target', target, check=False).returncode, 0)

    def test_single_workflow_cli(self):
        self.assertNotIn('--profile', invoke(INIT, '--help').stdout)
        for old in ('light', 'product'):
            self.assertEqual(invoke(INIT, '--profile', old, '--list-keys',
                                    check=False).returncode, 2)
        keys = invoke(INIT, '--agent', 'both', '--list-keys').stdout.splitlines()
        self.assertFalse(any(line.startswith(('PLAN_FILE=', 'LOG_SECTION=', 'CODEX_AGENT_',
                                              'AGENT_NAME=', 'AGENT_MODEL=')) for line in keys))

    def test_upgrade_preserves_records_and_custom_settings(self):
        target = self.base / 'existing'
        values = make_values(self.base, 'codex', TASKS_FILE='docs/work.md',
                             CODEX_EXECUTOR_1_MODEL='custom')
        self.install(target, 'codex', values)
        settings = target / '.harness.values'
        original = settings.read_text()
        settings.write_text('HARNESS_PROFILE=product\n' + original)
        plan = target / 'docs/work.md'
        plan.write_text('## Сейчас\n- [>] Keep this checkpoint\n')
        archive = target / VALUES['TASKS_ARCHIVE_FILE']
        archive.write_text('Earlier work\n')
        invoke(INIT, '--target', target, '--dry-run')
        self.assertIn('HARNESS_PROFILE=product', settings.read_text())
        invoke(INIT, '--target', target)
        self.assertEqual(settings.read_text(), original)
        self.assertEqual(plan.read_text(), '## Сейчас\n- [>] Keep this checkpoint\n')
        self.assertEqual(archive.read_text(), 'Earlier work\n')
        self.assertFalse((target / '.claude').exists())

    def test_old_single_plan_requires_migration_before_writes(self):
        target = self.base / 'old'
        target.mkdir()
        for marker in ('HARNESS_PROFILE=light\n', 'PLAN_FILE=work.md\n'):
            files = {'.harness.values': marker, 'work.md': 'history', 'DECISIONS.md': 'choices'}
            for name, body in files.items():
                (target / name).write_text(body)
            result = invoke(INIT, '--target', target, '--values', make_values(self.base, 'both'),
                            '--agent', 'both', check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('CUSTOMIZE.md', result.stderr)
            self.assertEqual({p.name: p.read_text() for p in target.iterdir()}, files)

    def test_checks_for_standalone_and_delegated_changes(self):
        target = self.base / 'checks'
        self.install(target, 'both', make_values(self.base, 'both'))
        main = (target / 'AGENTS.md').read_text()
        self.assertIn('Skip epic planning', main)
        self.assertIn('before edits', main)
        self.assertIn('without arguments', main)
        self.assertIn('./scripts/lint.sh', main)
        scopes = {
            'Prose only': 'content and links',
            'Local, low risk': 'targeted tests before and after',
            'Cross-module': 'full suite and consumer scenario',
            'Critical or uncertain': 'full suite before and after',
            'Epic closure': 'full suite',
        }
        for scope, checks in scopes.items():
            self.assertRegex(main, rf'(?m)^- {scope}.*{checks}')
        self.assertIn('one entry per outcome', main)
        self.assertIn('checkpoint', main)
        self.assertIn('related subtasks', (target / 'PROGRESS.md').read_text())
        self.assertNotIn('ASSUMPTION_MARKER=', (target / '.harness.values').read_text())
        self.assertNotIn('MARKER_LANG=', (target / '.harness.values').read_text())
        for number in (1, 2):
            name = f'executor-{number}'
            codex = tomllib.loads((target / f'.codex/agents/{name}.toml').read_text())
            for prompt in (codex['developer_instructions'],
                           (target / f'.claude/agents/{name}.md').read_text()):
                self.assertIn("Reuse Main's baseline", prompt)
                self.assertIn('write a failing test first', ' '.join(prompt.split()))
                self.assertIn('without weakening tests', ' '.join(prompt.split()))
                self.assertNotIn('Mark each inline', prompt)
                self.assertNotIn('exactly four sections', prompt)

    def test_diagnosis_precedes_expert_escalation(self):
        target = self.base / 'diagnosis'
        self.install(target, 'both', make_values(self.base, 'both'))
        for directory in CLIENT_DIRS.values():
            skill = target / directory / 'skills/debugging/SKILL.md'
            body = ' '.join(skill.read_text().split())
            self.assertLess(body.index('cheapest safe check'), body.index('expert analysis'))
            self.assertIn('blocks a decision', body)
            self.assertIn('no cheap check remains', body)

    def test_setup_skill_is_required_in_source_repository(self):
        self.assertIn('must load and follow `setup-harness` before', (ROOT / 'AGENTS.md').read_text())
        self.assertTrue((ROOT / 'CLAUDE.md').read_text().startswith('@AGENTS.md\n'))

    def test_debugging_trigger_in_diagnostic_roles(self):
        target = self.base / 'repo'
        self.install(target, 'both', make_values(self.base, 'both'))
        for name in ('executor-1', 'executor-2', 'reviewer'):
            with self.subTest(role=name):
                claude = (target / f'.claude/agents/{name}.md').read_text()
                codex = tomllib.loads((target / f'.codex/agents/{name}.toml').read_text())
                for prompt in (claude, codex['developer_instructions']):
                    self.assertIn('must load and follow `debugging`', ' '.join(prompt.split()))

    def test_index_rule_is_shared_by_all_agents(self):
        target = self.base / 'repo'
        values = make_values(self.base, 'both', INDEX_SECTION='## Choices',
                             PITFALLS_SECTION='## Lessons', DECISIONS_FILE='docs/choices.md')
        self.install(target, 'both', values)
        main = (target / 'AGENTS.md').read_text()
        rule = main.split('## Indexed records\n\n', 1)[1].split('\n\n', 1)[0]
        self.assertIn('search the index first', rule)
        self.assertIn('`docs/choices.md` → `## Choices`', rule)
        self.assertIn('`PROGRESS.md` → `## Lessons`', rule)
        self.assertIn('Read only matching', rule)
        self.assertIn('explicitly requires it', rule)
        for name in ('architect', 'executor-1', 'executor-2', 'reviewer', 'verifier'):
            with self.subTest(role=name):
                claude = (target / f'.claude/agents/{name}.md').read_text()
                codex = tomllib.loads((target / f'.codex/agents/{name}.toml').read_text())
                self.assertEqual(claude.count(rule), 1)
                self.assertEqual(codex['developer_instructions'].count(rule), 1)

    def test_assignment_effort_rules_for_both_clients(self):
        target = self.base / 'effort'
        values = make_values(self.base, 'both', PROGRESS_FILE='docs/status.md')
        self.install(target, 'both', values)
        main = (target / 'AGENTS.md').read_text()
        policy = main.split('## Subagent effort\n', 1)[1].split('\n## ', 1)[0]
        for term in ('user', 'default', 'assignment', 'retry count', '`docs/status.md`'):
            self.assertIn(term, ' '.join(policy.lower().split()))
        rules = {
            'planning': ('decider', '`xhigh`', 'conflicting constraints'),
            'delegation': ('implementer', '`high`', 'concurrency'),
            'verification': ('verifier', '`high`', 'invariant'),
            'debugging': ('reviewer', '`xhigh`', 'multiple causes'),
        }
        for client, directory in CLIENT_DIRS.items():
            for skill, terms in rules.items():
                with self.subTest(client=client, skill=skill):
                    body = (target / directory / 'skills' / skill / 'SKILL.md').read_text()
                    for term in terms:
                        self.assertIn(term, ' '.join(body.split()))

    def test_codex_role_effort(self):
        assignments = {
            'DECIDER': ('architect', 'xhigh'),
            'EXECUTOR_1': ('executor-1', 'high'),
            'EXECUTOR_2': ('executor-2', 'low'),
            'VERIFIER': ('verifier', 'medium'),
            'REVIEWER': ('reviewer', 'high'),
        }
        settings = {f'CODEX_{role}_REASONING_EFFORT': effort
                    for role, (_, effort) in assignments.items()}
        settings.update({f'CODEX_{role}_MODEL': '' for role in assignments})
        settings['CODEX_REVIEWER_MODEL'] = 'gpt-6.2-sol'
        values = make_values(self.base, 'codex', **settings)
        target = self.base / 'repo'
        self.install(target, 'codex', values)
        for name, effort in assignments.values():
            role = tomllib.loads((target / f'.codex/agents/{name}.toml').read_text())
            self.assertEqual(role['model_reasoning_effort'], effort)
            self.assertEqual(role.get('model'), 'gpt-6.2-sol' if name == 'reviewer' else None)
        main_config = tomllib.loads((target / '.codex/config.toml').read_text())
        self.assertNotIn('model', main_config)
        self.assertNotIn('model_reasoning_effort', main_config)

    def test_report_override_is_separate_from_project_language(self):
        target = self.base / 'repo'
        values = make_values(self.base, 'both', REPORT_LANG='русский')
        self.install(target, 'both', values)
        codex = tomllib.loads((target / '.codex/agents/executor-1.toml').read_text())
        claude = (target / '.claude/agents/executor-1.md').read_text()
        body = codex['developer_instructions']
        self.assertEqual(body, claude.split('---\n\n', 1)[1])
        self.assertIn('русский', body)
        self.assertIn('Localize the headings', body)
        self.assertEqual(re.findall(r'^### (.+)$', body, re.MULTILINE),
                         ['Changes', 'Verification'])
        self.assertIn('Optional sections', body)
        self.assertIn('Assumptions', body)
        self.assertIn('Open decisions', body)
        instructions = (target / 'AGENTS.md').read_text()
        self.assertIn('current conversation language', instructions)
        self.assertNotIn('русский', instructions)
        self.assertNotIn('Russian', instructions)
        decider = (target / '.claude/agents/architect.md').read_text()
        self.assertIn('Status: proposed', decider)
        self.assertIn('### Verification', decider)

    def test_language_follows_conversation_with_empty_or_missing_override(self):
        for omit in (False, True):
            with self.subTest(omit=omit):
                target = self.base / f'lang-{omit}'
                values = make_values(self.base, 'both', REPORT_LANG='',
                                     INDEX_SECTION='## Índice', ACTIVE_SECTION='## En curso',
                                     PITFALLS_SECTION='## Errores', PITFALLS_FULL_SECTION='## Detalles')
                if omit:
                    values.write_text(values.read_text().replace('REPORT_LANG=\n', ''))
                self.install(target, 'both', values)
                for folder, pattern in (('.codex', '*.toml'), ('.claude', '*.md')):
                    for path in (target / folder / 'agents').glob(pattern):
                        if path.name != 'README.md':
                            self.assertIn('current conversation language supplied by Main',
                                          path.read_text(), str(path))
                self.assertIn('REPORT_LANG=\n', (target / '.harness.values').read_text())
                self.assertIn('Pass that language to each agent', (target / 'AGENTS.md').read_text())
                self.assertIn('## Índice', (target / '.harness/project.md').read_text())
                self.assertIn('## Índice', (target / 'DECISIONS.md').read_text())
                self.assertIn('## En curso', (target / 'TASKS.md').read_text())
                progress = target / 'PROGRESS.md'
                history = progress.read_text() + '\n2026-01-01  Пример · сбой\n'
                progress.write_text(history)
                archive = target / VALUES['PROGRESS_ARCHIVE_FILE']
                archive.write_text('## Detalles\n2026-01-01  Example · failure\n')
                invoke(sys.executable, target / 'scripts/check_harness_indexes.py')
                invoke(INIT, '--target', target)
                self.assertEqual(progress.read_text(), history)

    def test_routing_and_saved_roles(self):
        target = self.base / 'repo'
        values = make_values(self.base, 'both',
                             CODEX_VERIFIER_REASONING_EFFORT='medium',
                             CODEX_REVIEWER_MODEL='custom-model')
        self.install(target, 'both', values)
        settings = (target / '.harness/project.md').read_text()
        for term in ('executor-1', 'executor-2', 'verifier', 'reviewer', 'architect'):
            self.assertIn(term, settings)
        self.assertIn('xhigh', (target / '.agents/skills/debugging/SKILL.md').read_text())
        self.assertIn('NOT RUN', (target / '.agents/skills/verification/SKILL.md').read_text())
        roles = {p.stem: tomllib.loads(p.read_text()) for p in (target / '.codex/agents').glob('*.toml')}
        self.assertEqual(roles['verifier']['model_reasoning_effort'], 'medium')
        self.assertEqual(roles['reviewer']['model'], 'custom-model')
        self.assertIn('NOT RUN', roles['executor-1']['developer_instructions'])
        for name, tier in [('verifier', 'claude-sonnet-5-5'), ('reviewer', 'claude-opus-5-5')]:
            text = roles[name]['developer_instructions']
            self.assertIn('Read-only', text)
            self.assertNotIn('Write only within', text)
            claude = (target / f'.claude/agents/{name}.md').read_text()
            self.assertIn('tools: Read, Grep, Glob\n', claude)
            self.assertIn(f'model: "{tier}"', claude)
        original = (target / '.harness.values').read_bytes()
        keys = invoke(INIT, '--target', target, '--list-keys').stdout
        self.assertIn('CODEX_VERIFIER_REASONING_EFFORT=medium', keys)
        self.assertIn('CODEX_REVIEWER_MODEL=custom-model', keys)
        self.assertNotIn('kept existing', invoke(INIT, '--target', target).stdout)
        self.assertEqual(original, (target / '.harness.values').read_bytes())

    def test_defaults_and_explicit_inheritance(self):
        target = self.base / 'defaults'
        values = make_values(self.base, 'codex')
        settings = dict(line.split('=', 1) for line in values.read_text().splitlines()
                        if not line.startswith('CODEX_'))
        settings.update(CODEX_DECIDER_MODEL='', CODEX_DECIDER_REASONING_EFFORT='')
        config = self.base / 'values.json'
        config.write_text(json.dumps(settings))
        invoke(INIT, '--target', target, '--agent', 'codex', '--values-json', config)
        roles = target / '.codex/agents'
        decider = tomllib.loads((roles / 'architect.toml').read_text())
        self.assertNotIn('model', decider)
        self.assertNotIn('model_reasoning_effort', decider)
        self.assertEqual(tomllib.loads((roles / 'verifier.toml').read_text())['model'], 'gpt-6.2-sol')
        self.assertNotIn('model', tomllib.loads((target / '.codex/config.toml').read_text()))

    def test_claude_role_defaults_and_overrides(self):
        values = make_values(self.base, 'claude')
        config = self.base / 'claude.json'
        settings = dict(line.split('=', 1) for line in values.read_text().splitlines()
                        if not line.startswith('CLAUDE_'))
        settings['PROJECT_CONTEXT'] = CONTEXT
        config.write_text(json.dumps(settings))
        target = self.base / 'claude'
        invoke(INIT, '--target', target, '--agent', 'claude', '--values-json', config)
        roles = target / '.claude/agents'
        for name in ('architect', 'reviewer', 'executor-1', 'executor-2', 'verifier'):
            with self.subTest(role=name):
                header = (roles / f'{name}.md').read_text().split('---', 2)[1]
                model, effort = (('claude-opus-5-5', 'high') if name in ('architect', 'reviewer')
                                 else ('claude-sonnet-5-5', 'medium'))
                self.assertIn(f'model: "{model}"', header)
                self.assertIn(f'effort: "{effort}"', header)
        self.assertNotIn('model', json.loads((target / '.claude/settings.json').read_text()))
        target = self.base / 'custom'
        settings.update(CLAUDE_EXECUTOR_1_MODEL='inherit', CLAUDE_EXECUTOR_1_REASONING_EFFORT='high',
                        CLAUDE_EXECUTOR_2_MODEL='', CLAUDE_EXECUTOR_2_REASONING_EFFORT='')
        config.write_text(json.dumps(settings))
        invoke(INIT, '--target', target, '--agent', 'claude', '--values-json', config)
        roles = target / '.claude/agents'
        first = (roles / 'executor-1.md').read_text()
        self.assertIn('model: "inherit"', first)
        self.assertIn('effort: "high"', first)
        second = (roles / 'executor-2.md').read_text().split('---', 2)[1]
        self.assertNotIn('model:', second)
        self.assertNotIn('effort:', second)
        listing = invoke(INIT, '--target', target, '--list-keys').stdout
        self.assertIn('CLAUDE_EXECUTOR_1_REASONING_EFFORT=high', listing)
        self.assertIn('CLAUDE_EXECUTOR_2_MODEL=\n', listing)

    def test_claude_effort_validation(self):
        target = self.base / 'bad-effort'
        values = make_values(self.base, 'both', CLAUDE_REVIEWER_REASONING_EFFORT='unknown')
        for options in [('--dry-run',), ()]:
            result = self.install(target, 'both', values, *options, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('CLAUDE_REVIEWER_REASONING_EFFORT', result.stderr)
            self.assertFalse(list(target.glob('*')))

    def test_claude_legacy_values(self):
        target = self.base / 'legacy'
        values = make_values(self.base, 'claude')
        legacy = [line for line in values.read_text().splitlines() if not line.startswith('CLAUDE_')]
        models = ['MODEL_HIGH=opus', 'MODEL_LOW=haiku', 'EXECUTOR_1_MODEL=sonnet',
                  'EXECUTOR_2_MODEL=inherit']
        values.write_text('\n'.join(legacy + models))
        self.install(target, 'claude', values)
        roles = target / '.claude/agents'
        for name, model in [('architect', 'opus'), ('reviewer', 'opus'), ('verifier', 'haiku'),
                            ('executor-1', 'sonnet'), ('executor-2', 'inherit')]:
            self.assertIn(f'model: "{model}"', (roles / f'{name}.md').read_text())
        saved = target / '.harness.values'
        old = [line for line in saved.read_text().splitlines() if not line.startswith('CLAUDE_')]
        saved.write_text('\n'.join(old + models) + '\n')
        reviewer = roles / 'reviewer.md'
        reviewer.write_text('Keep my custom role')
        (roles / 'architect.md').unlink()
        invoke(INIT, '--target', target)
        self.assertIn('model: "opus"', (roles / 'architect.md').read_text())
        self.assertEqual(reviewer.read_text(), 'Keep my custom role')
        self.assertIn('CLAUDE_VERIFIER_MODEL=haiku', saved.read_text())

    def test_example_matches_installer(self):
        example = (ROOT / 'harness.values.example').read_text().splitlines()
        entries = [line for line in example if line and not line.startswith('#')]
        output = invoke(INIT, '--agent', 'both', '--list-keys')
        self.assertEqual(entries, output.stdout.splitlines())

    def test_reference_covers_installer_fields_and_readme_defaults(self):
        lines = invoke(INIT, '--agent', 'both', '--list-keys').stdout.splitlines()
        keys = {line.split('=', 1)[0] for line in lines}
        reference = (ROOT / 'placeholders.md').read_text()
        documented = set()
        fields = re.findall(r'^\| `([A-Z][A-Z_0-9]+)` \|', reference, re.MULTILINE)
        fields.extend(re.findall(r'`((?:CODEX|CLAUDE)_\w+_REASONING_EFFORT)`', reference))
        for field in fields:
            if 'EXECUTOR_N_' in field:
                documented.update(field.replace('EXECUTOR_N_', f'EXECUTOR_{n}_') for n in (1, 2))
            else:
                documented.add(field)
        self.assertEqual(keys, documented)
        defaults = {line for line in lines if line.startswith(('CODEX_', 'CLAUDE_'))}
        readme = (ROOT / 'README.md').read_text()
        self.assertEqual(defaults, set(re.findall(r'^(?:CODEX|CLAUDE)_\w+=.*$', readme, re.MULTILINE)))

    def test_local_guide_links(self):
        for guide in ROOT.glob('*.md'):
            for link in re.findall(r'\]\(([^)]+)\)', guide.read_text()):
                if '://' in link:
                    continue
                with self.subTest(guide=guide.name, link=link):
                    name, _, anchor = link.partition('#')
                    target = ROOT / name if name else guide
                    self.assertTrue(target.exists())
                    if anchor:
                        headings = re.findall(r'^#+ (.+)$', target.read_text(), re.MULTILINE)
                        self.assertIn(anchor, {h.lower().replace(' ', '-') for h in headings})

    def test_claude_then_add_codex(self):
        target = self.base / 'expand'
        values = make_values(self.base, 'claude')
        self.install(target, 'claude', values)
        self.install(target, 'codex')
        self.assertTrue((target / '.claude/agents/verifier.md').exists())
        reviewer = tomllib.loads((target / '.codex/agents/reviewer.toml').read_text())
        self.assertEqual(reviewer['model'], 'gpt-6.3-astra')
        self.assertEqual(reviewer['model_reasoning_effort'], 'high')
        self.assertIn('HARNESS_AGENT=both', (target / '.harness.values').read_text())

    def test_reserved_names(self):
        target = self.base / 'conflict'
        values = make_values(self.base, 'codex', EXECUTOR_1_NAME='verifier')
        result = self.install(target, 'codex', values, '--dry-run', check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('verifier.toml', result.stderr)
        self.assertFalse(target.exists())

    def test_removed_server_option_is_rejected_before_install(self):
        target = self.base / 'unused'
        self.assertNotIn('--context7', invoke(INIT, '--help').stdout)
        result = self.install(target, 'both', make_values(self.base, 'both'), '--context7', check=False)
        self.assertEqual(result.returncode, 2)
        self.assertIn('--context7', result.stderr)
        self.assertFalse(target.exists())

    def test_install_preserves_mcp_settings_and_explicit_tool_lists(self):
        target = self.base / 'project'
        (target / '.codex').mkdir(parents=True)
        claude = target / '.mcp.json'
        codex = target / '.codex/config.toml'
        claude.write_text('{"mcpServers": {"other": {"command": "echo"}}}\n')
        codex.write_text('# Keep this comment\n[mcp_servers.other]\ncommand = "echo"\n')
        codex.chmod(0o600)
        original = (claude.read_bytes(), codex.read_bytes())
        values = make_values(self.base, 'both', MCP_NOTE='Use existing docs.',
                             DOCS_MCP='local docs', AGENT_TOOLS_READONLY='Read, Grep')
        self.install(target, 'both', values, '--dry-run')
        self.assertEqual((claude.read_bytes(), codex.read_bytes()), original)
        self.install(target, 'both', values)
        self.install(target, 'both')
        self.assertEqual((claude.read_bytes(), codex.read_bytes()), original)
        self.assertEqual(codex.stat().st_mode & 0o777, 0o600)
        self.assertIn('Use existing docs.', (target / 'AGENTS.md').read_text())
        role = (target / '.claude/agents/architect.md').read_text()
        self.assertIn('tools: Read, Grep\n', role)
        self.assertIn('via local docs', role)

    def test_add_client_and_retry_preserves_work(self):
        values = make_values(self.base, 'claude')
        target = self.base / 'repo'
        self.install(target, 'claude', values)
        plan_path = target / 'TASKS.md'
        skill_path = target / '.claude/skills/add-subagent/SKILL.md'
        skill_path.unlink()  # Installation made before the skill was added.
        handoff = '\n- [>] 1 Продолжить\n      Дальше: проверить api.py\n'
        plan_path.write_text(plan_path.read_text() + handoff)
        current_instructions = (target / 'AGENTS.md').read_text()
        (self.base / 'context.txt').unlink()
        self.install(target, 'codex')
        self.assertIn(handoff, plan_path.read_text())
        self.assertEqual((target / 'AGENTS.md').read_text(), current_instructions)
        result = self.install(target, 'both')
        self.assertTrue(skill_path.is_file())
        self.assertIn('kept existing: TASKS.md', result.stdout)
        self.assertIn(handoff, plan_path.read_text())

    def test_preflight_rejects_invalid_render_and_paths(self):
        for number, overrides in enumerate((
            {'DECISION_MODE': 'unsupported'},
            {'PROJECT_NAME': '{{UNRESOLVED}}'},
            {'TASKS_FILE': '../outside.md'},
            {'TASKS_FILE': 'AGENTS.md'},
            {'TASKS_FILE': '.harness/skills.json'},
            {'TASKS_FILE': 'docs', 'DECISIONS_FILE': 'docs/decisions.md'},
            {'TASKS_ARCHIVE_FILE': '../outside.md'},
            {'TASKS_ARCHIVE_FILE': 'TASKS.md'},
            {'TASKS_ARCHIVE_FILE': 'scripts/test.sh'},
            {'TASKS_ARCHIVE_FILE': VALUES['PROGRESS_ARCHIVE_FILE']},
            {'DECISIONS_ARCHIVE_FILE': 'docs'},
            {'TEST_INVOCATION': '('},
        )):
            with self.subTest(overrides=overrides):
                values = make_values(self.base, 'both', **overrides)
                target = self.base / f'target-{number}'
                dry = self.install(target, 'both', values, '--dry-run', check=False)
                self.assertNotEqual(dry.returncode, 0)
                self.assertFalse(target.exists())
                result = self.install(target, 'both', values, check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(list(target.iterdir()), [])

    def test_legacy_values_and_explicit_precedence(self):
        values = make_values(
            self.base, 'claude',
            TEST_INVOCATION="""bash -c "printf '%s\\n' ${RUNNER_ARGS}" """.rstrip(),
        )
        target = self.base / 'legacy'
        target.mkdir()
        (target / '.harness.values').write_text(
            values.read_text().replace('PROJECT_CONTEXT=@context.txt', 'PROJECT_CONTEXT=@missing.txt'),
        )
        (target / 'CLAUDE.md').write_text('Старые инструкции\n')
        self.install(target, 'codex', values=values)
        self.assertEqual((target / 'CLAUDE.md').read_text(), 'Старые инструкции\n')
        self.assertNotIn('HARNESS_PROFILE', (target / '.harness.values').read_text())
        args = invoke(target / 'scripts/test.sh', '-k', 'api and auth')
        self.assertEqual(args.stdout.splitlines(), ['-k', 'api and auth'])

    def test_default_client_and_existing_project_config(self):
        values = make_values(self.base, 'claude', GOAL_FILE='Project Docs/goals.md')
        target = self.base / 'existing'
        (target / '.claude').mkdir(parents=True)
        config = target / '.claude/settings.json'
        config.write_text('{"permissions": {"allow": ["Read"]}}\n')
        result = invoke(INIT, '--target', target, '--values', values)
        self.assertIn('kept existing: .claude/settings.json', result.stdout)
        self.assertEqual(config.read_text(), '{"permissions": {"allow": ["Read"]}}\n')
        self.assertTrue((target / 'Project Docs/goals.md').exists())
        self.assertIn('`Project Docs/goals.md`', (target / 'AGENTS.md').read_text())
        self.assertEqual([line for line in (target / 'CLAUDE.md').read_text().splitlines()
                          if line.startswith('@')], ['@AGENTS.md'])
        self.assertFalse((target / '.codex').exists())

    def test_setup_json_round_trip(self):
        values = make_values(self.base, 'both')
        entries = dict(line.split('=', 1) for line in values.read_text().splitlines())
        context = '@путь — часть текста\nВторая строка с "кавычками" и \\'
        entries['PROJECT_CONTEXT'] = context
        path = self.base / 'setup.json'
        path.write_text(json.dumps(entries))
        target = self.base / 'dialog project'
        args = (INIT, '--target', target, '--agent', 'both',
                '--values-json', path)

        invoke(*args, '--dry-run')
        self.assertFalse(target.exists())
        invoke(*args)
        self.assertIn(context, (target / 'AGENTS.md').read_text())
        self.assertFalse((target / '.agents/skills/setup-harness').exists())
        self.assertFalse((target / '.claude/skills/setup-harness').exists())
        path.unlink()
        (target / 'AGENTS.md').unlink()
        invoke(INIT, '--target', target)
        self.assertIn(context, (target / 'AGENTS.md').read_text())

    def test_setup_json_rejects_non_string_values(self):
        path = self.base / 'invalid.json'
        path.write_text('{"BIG_FILE_LIMIT_KB": 50}')
        target = self.base / 'target'
        result = invoke(INIT, '--target', target, '--values-json', path, '--dry-run', check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('string values', result.stderr)
        self.assertFalse(target.exists())

    def test_installations_can_add_both_clients_concurrently(self):
        values = make_values(self.base, 'both')
        target = self.base / 'concurrent'
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            installs = [pool.submit(self.install, target, client, values)
                        for client in ('claude', 'codex')]
            for install in installs:
                install.result()
        self.assertTrue((target / 'CLAUDE.md').exists())
        self.assertTrue((target / '.codex/agents/executor-1.toml').exists())
        self.assertIn('CLAUDE_EXECUTOR_1_MODEL=claude-sonnet-5-5', (target / '.harness.values').read_text())
        self.assertIn('CODEX_EXECUTOR_1_MODEL=gpt-6.2-sol', (target / '.harness.values').read_text())

    def test_decision_index(self):
        target = self.base / 'repo'
        values = make_values(self.base, 'codex', DECISION_PREFIX='ADR.',
                             INDEX_SECTION='## Índice')
        self.install(target, 'codex', values)
        checker = target / 'scripts/check_harness_indexes.py'
        path = target / 'DECISIONS.md'
        original = path.read_text()
        rows = ('ADR.01 · Cache · superseded by ADR.02\n'
                'ADR.02 · Storage · accepted\n')
        bodies = ('## ADR.02 Storage\nEstado: accepted\nDate: 2026-01-01\n'
                  '## ADR.01 Cache — superseded by ADR.02, 2026-01-01\n')
        example = '```md\nADR.03 · Test · proposed\n## ADR.04 Test\n```\n'
        path.write_text(original + '\n' + example + rows + 'ADRx03 Ignored\n' + bodies)
        invoke(sys.executable, checker)
        for index, text, expected in [
            (rows.replace('ADR.01', 'ADR.03'), bodies,
             ['ADR.01 missing from index', 'ADR.03 missing body']),
            (rows * 2, bodies * 2, ['duplicate index entry ADR.01', 'duplicate body ADR.02']),
            (rows, bodies.replace('accepted', 'proposed'), ['ADR.02 index accepted, body proposed']),
            (rows, bodies.replace('by ADR.02', 'by ADR.03'),
             ['ADR.01 index superseded by ADR.02, body superseded by ADR.03']),
            (rows.replace('accepted', ''), bodies, ['ADR.02 missing index status']),
        ]:
            with self.subTest(expected=expected):
                path.write_text(original + '\n' + index + text)
                result = invoke(sys.executable, checker, check=False)
                self.assertEqual(result.returncode, 1)
                for error in expected:
                    self.assertIn(error, result.stderr)
        path.write_text(original + '\n' + rows * 2 + bodies * 2)
        result = invoke(sys.executable, checker, '--hook', input='{}')
        self.assertIn('(+1 more)', json.loads(result.stdout)['reason'])
        self.assertEqual(invoke(sys.executable, checker, '--hook', input='{').stdout, '')

    def test_pitfall_index(self):
        target = self.base / 'repo'
        values = make_values(self.base, 'codex')
        self.install(target, 'codex', values)
        checker = target / 'scripts/check_harness_indexes.py'
        progress = target / 'PROGRESS.md'
        archive = target / VALUES['PROGRESS_ARCHIVE_FILE']
        self.assertFalse(archive.exists())
        invoke(sys.executable, checker)
        archive.write_text('## Разборы\n2026-02-01  Missing from index\n')
        self.assertIn('index 0, archive 1', invoke(sys.executable, checker, check=False).stderr)
        rows = '2026-02-01  First\n2026-02-01  Second\n'
        progress.write_text(progress.read_text() + '\n' + rows + '## Later\n2026-01-01  Other\n')
        original = '## Разборы\n'
        archive.write_text(original + '~~~md\n2026-02-02  Example\n~~~\n' + rows)
        invoke(sys.executable, checker)
        for text, expected in [
            (original + rows.replace('02-01', '02-02', 1),
             ['2026-02-01: index 2, archive 1', '2026-02-02: index 0, archive 1']),
            (original + rows + '2026-02-29  Wrong\n', ['invalid date 2026-02-29']),
            (original + original, ['duplicate ## Разборы']),
            ('## Разборы прошлых лет\n' + rows, ['missing ## Разборы']),
        ]:
            with self.subTest(expected=expected):
                archive.write_text(text)
                result = invoke(sys.executable, checker, check=False)
                self.assertEqual(result.returncode, 1)
                for error in expected:
                    self.assertIn(error, result.stderr)
        archive.unlink()
        result = invoke(sys.executable, checker, check=False)
        self.assertIn(VALUES['PROGRESS_ARCHIVE_FILE'], result.stderr)

    def test_hook_commands(self):
        values = make_values(self.base, 'both')
        target = self.base / 'repo with spaces'
        self.install(target, 'both', values)
        invoke('git', 'init', '-q', target)
        subdir = target / 'src'
        subdir.mkdir()
        large = subdir / 'large.txt'
        large.write_text('x' * 2048)

        for agent, config in (('claude', '.claude/settings.json'), ('codex', '.codex/hooks.json')):
            with self.subTest(agent=agent):
                hooks = json.loads((target / config).read_text())['hooks']
                bash = next(entry for entry in hooks['PreToolUse'] if 'Bash' in entry['matcher'])
                bash_cmd = bash['hooks'][0]['command']
                stop_cmd = hooks['Stop'][0]['hooks'][0]['command']
                env = {'CLAUDE_PROJECT_DIR': str(target), 'PATH': '/usr/bin:/bin'}

                def run_hook(command, payload, cwd=target):
                    return invoke('bash', '-c', command, input=json.dumps(payload), cwd=cwd,
                                  env=env).stdout

                shell = {'tool_name': 'Bash', 'cwd': str(target),
                         'tool_input': {'command': 'cat large.txt', 'workdir': 'src'}}
                output = json.loads(run_hook(bash_cmd, shell))['hookSpecificOutput']
                self.assertEqual(output['permissionDecision'], 'deny')
                self.assertIn('Use grep or sed -n', output['permissionDecisionReason'])
                shell['tool_input']['command'] = 'cat large.txt large.txt'
                output = json.loads(run_hook(bash_cmd, shell))['hookSpecificOutput']
                self.assertIn('(+1 more)', output['permissionDecisionReason'])
                shell['tool_input']['command'] = 'sed -n "1,2p" large.txt'
                self.assertEqual(run_hook(bash_cmd, shell), '')
                decision_path = target / 'DECISIONS.md'
                original = decision_path.read_text()
                self.assertEqual(run_hook(stop_cmd, {'cwd': str(subdir)}, cwd=subdir), '')
                decision_path.write_text(original + DECISION)
                output = json.loads(run_hook(stop_cmd, {'cwd': str(subdir)}, cwd=subdir))
                self.assertEqual(output['decision'], 'block')
                self.assertEqual(output['reason'], 'DECISIONS.md: D-001 missing from index.')
                self.assertEqual(run_hook(stop_cmd, {'stop_hook_active': True}), '')
                checker = target / 'scripts/check_harness_indexes.py'
                self.assertEqual(invoke(sys.executable, checker, check=False).returncode, 1)
                decision_path.write_text(original + '\nD-001  Решение — proposed\n' + DECISION)
                self.assertEqual(invoke(sys.executable, checker, cwd=subdir).returncode, 0)
                decision_path.write_text(original)

        read = {'tool_name': 'Read', 'tool_input': {'file_path': str(large)}}
        guard = target / '.claude/hooks/read_guard.py'
        result = invoke(sys.executable, guard, input=json.dumps(read))
        output = json.loads(result.stdout)['hookSpecificOutput']
        self.assertEqual(output['permissionDecision'], 'deny')
        self.assertIn('use Read with offset and limit', output['permissionDecisionReason'])
        read['tool_input']['limit'] = 10
        self.assertEqual(invoke(sys.executable, guard, input=json.dumps(read)).stdout, '')


class SkillUpdateTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='skill-update-')
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.source = self.base / 'distribution'
        self.target = self.base / 'target project'
        shutil.copytree(ROOT / 'templates', self.source / 'templates')
        for name in ('init.sh', 'install.py', 'installer_io.py', 'skill_updates.py'):
            shutil.copy2(ROOT / name, self.source / name)
        self.command = (self.source / 'init.sh', '--target', self.target)
        self.catalog = self.source / 'templates/skills/versions.json'
        # Simulate two releases independently of the real checkout's versions.
        self.catalog.write_text(json.dumps({name: '1.0.0' for name in SKILLS}))
        self.registry = self.target / '.harness/skills.json'

    def install(self, client='both'):
        values = make_values(self.base, client, EXECUTOR_1_NAME='orders',
                             TASKS_FILE='my plan.md', INDEX_SECTION='## Registro',
                             REFERENCE_DOCS_TABLE='See private-spec.md for contracts')
        invoke(*self.command, '--agent', client, '--values', values)

    def path(self, name, client='codex'):
        return self.target / CLIENT_DIRS[client] / 'skills' / name / 'SKILL.md'

    def publish(self, name):
        source = self.catalog.parent / name / 'SKILL.md'
        content = source.read_bytes() + b'\nUpdated instructions.\n'
        source.write_bytes(content)
        versions = json.loads(self.catalog.read_bytes())
        versions[name] = '1.1.0'
        self.catalog.write_text(json.dumps(versions))
        return content

    def snapshot(self):
        return {p: p.read_bytes() for p in self.target.rglob('*') if p.is_file()}

    def test_preview_selective_bulk_and_noop(self):
        self.install()
        settings = self.target / '.harness/project.md'
        for text in ('orders', 'my plan.md', '## Registro', 'private-spec.md'):
            self.assertIn(text, settings.read_text())
            for name in SKILLS:
                self.assertNotIn(text, self.path(name).read_text())
        settings.write_text(settings.read_text() + '\nLocal routing rule.\n')
        (self.target / 'my plan.md').write_text('Work in progress\n')
        planning = self.publish('planning')
        verification = self.publish('verification')
        before = self.snapshot()
        dry = invoke(*self.command, '--update-skills', '--dry-run')
        self.assertIn('1.0.0 -> 1.1.0', dry.stdout)
        self.assertEqual(before, self.snapshot())
        invoke(*self.command, '--update-skill', 'verification')
        for client in CLIENT_DIRS:
            before[self.path('verification', client)] = verification
        before[self.registry] = self.registry.read_bytes()
        self.assertEqual(before, self.snapshot())
        invoke(*self.command, '--update-skills')
        for client in CLIENT_DIRS:
            before[self.path('planning', client)] = planning
        before[self.registry] = self.registry.read_bytes()
        self.assertEqual(before, self.snapshot())
        entries = json.loads(before[self.registry])['clients']
        for roles in entries.values():
            self.assertEqual(roles['planning']['version'], '1.1.0')
            self.assertEqual(roles['planning']['sha256'], hashlib.sha256(planning).hexdigest())
        timestamps = {p: p.stat().st_mtime_ns for p in before}
        invoke(*self.command, '--update-skills')
        self.assertEqual(timestamps, {p: p.stat().st_mtime_ns for p in before})

    def test_local_change_survives_install_preview_and_update(self):
        self.install()
        local = self.path('debugging')
        local.write_text(local.read_text() + '\nMy own procedure.\n')
        original = self.registry.read_bytes()
        incoming = self.publish('debugging')
        invoke(*self.command)
        self.assertEqual(original, self.registry.read_bytes())
        before = self.snapshot()
        for extra in [('--dry-run',), ()]:
            result = invoke(*self.command, '--update-skills', *extra, check=False)
            self.assertEqual(result.returncode, 1)
            self.assertIn('-My own procedure.', result.stdout)
            self.assertIn('+Updated instructions.', result.stdout)
            self.assertEqual(before[local], local.read_bytes())
            if extra:
                self.assertEqual(before, self.snapshot())
        self.assertEqual(self.path('debugging', 'claude').read_bytes(), incoming)
        entries = json.loads(self.registry.read_bytes())['clients']
        self.assertEqual(entries['codex']['debugging']['version'], '1.0.0')
        self.assertEqual(entries['claude']['debugging']['version'], '1.1.0')
        local.write_bytes(incoming)
        invoke(*self.command, '--update-skill', 'debugging')
        self.assertEqual(json.loads(self.registry.read_bytes())['clients']['codex'], entries['claude'])

    def test_client_filter_and_recovery_without_private_values(self):
        self.install()
        (self.target / '.harness.values').unlink()
        content = self.publish('delegation')
        self.path('delegation').chmod(0o600)
        invoke(*self.command, '--agent', 'codex', '--update-skills')
        self.assertEqual(self.path('delegation').read_bytes(), content)
        self.assertEqual(self.path('delegation').stat().st_mode & 0o777, 0o600)
        self.assertNotEqual(self.path('delegation', 'claude').read_bytes(), content)
        self.path('delegation').unlink()
        invoke(*self.command, '--update-skill', 'delegation')
        self.assertFalse((self.target / '.harness.values').exists())
        for client in CLIENT_DIRS:
            self.assertEqual(self.path('delegation', client).read_bytes(), content)

    def test_old_workflow_and_unmanaged_skill_are_preserved(self):
        self.install('codex')
        self.registry.unlink()
        (self.target / '.harness/project.md').unlink()
        old = self.path('product-workflow')
        old.parent.mkdir()
        old.write_text('Old customized workflow')
        custom = self.path('planning')
        custom.write_text('Personal skill')
        before = self.snapshot()
        self.assertNotEqual(invoke(*self.command, '--update-skills', check=False).returncode, 0)
        self.assertEqual(before, self.snapshot())
        result = invoke(*self.command)
        self.assertIn('Legacy skill preserved', result.stdout)
        self.assertNotIn('planning', json.loads(self.registry.read_text())['clients']['codex'])
        self.assertEqual(invoke(*self.command, '--update-skills', check=False).returncode, 1)
        self.assertEqual(old.read_text(), 'Old customized workflow')
        self.assertEqual(custom.read_text(), 'Personal skill')

    def test_skill_templates_must_be_project_independent(self):
        self.install()
        self.publish('planning')
        source = self.catalog.parent / 'verification/SKILL.md'
        source.write_text(source.read_text() + '\n{{PROJECT_NAME}}\n')
        before = self.snapshot()
        result = invoke(*self.command, '--update-skills', check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('verification', result.stderr)
        self.assertEqual(before, self.snapshot())

    def test_invalid_selection_and_corrupt_registry_do_not_write(self):
        self.assertNotEqual(invoke(*self.command, '--update-skills', check=False).returncode, 0)
        self.assertFalse(self.target.exists())
        self.install('codex')
        self.publish('planning')
        before = self.snapshot()
        for args in [('--update-skill', '../planning'), ('--update-skills', '--agent', 'both'),
                     ('--update-skills', '--values', 'other'), ('--update-skills', '--list-keys'),
                     ('--update-skill', 'planning', '--update-skills')]:
            self.assertNotEqual(invoke(*self.command, *args, check=False).returncode, 0)
            self.assertEqual(before, self.snapshot())
        self.registry.write_text('{"format": 1, "clients": {"codex": {"planning": {}}}}')
        before = self.snapshot()
        self.assertNotEqual(invoke(*self.command, '--update-skills', check=False).returncode, 0)
        self.assertEqual(before, self.snapshot())

    def test_symlink_preflight_covers_all_clients(self):
        self.install()
        self.publish('planning')
        victim = self.path('verification')
        victim.unlink()
        victim.symlink_to(self.target / 'AGENTS.md')
        before = self.snapshot()
        result = invoke(*self.command, '--update-skills', check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('symlink', result.stderr)
        self.assertEqual(before, self.snapshot())


if __name__ == '__main__':
    unittest.main()
