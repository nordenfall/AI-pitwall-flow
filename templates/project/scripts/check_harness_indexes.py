#!/usr/bin/env python3
"""Check decision IDs, statuses and pitfall dates. Use --hook for Stop."""
from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
import sys

DECISIONS_FILE = "{{DECISIONS_FILE}}"
PROGRESS_FILE = "{{PROGRESS_FILE}}"
PROGRESS_ARCHIVE_FILE = "{{PROGRESS_ARCHIVE_FILE}}"
INDEX_SECTION = "{{INDEX_SECTION}}"
PITFALLS_SECTION = "{{PITFALLS_SECTION}}"
PITFALLS_FULL_SECTION = "{{PITFALLS_FULL_SECTION}}"
DECISION_PREFIX = "{{DECISION_PREFIX}}"

ID = re.escape(DECISION_PREFIX) + r'\d+'
ENTRY = re.compile(rf'({ID})(?=\s|$)')
STATUS = re.compile(rf'(?<![\w-])(accepted|proposed|superseded\s+by\s+{ID})'
                    r'(?=[`*]*\s*(?:$|[,.(·|—]))')
PITFALL = re.compile(r'(\d{4}-\d+-\d+)')


def sections(path):
    """Yield level-two headings and their text, skipping fenced examples."""
    heading, lines, fence = '', [], None
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.rstrip()
        if fence:
            if fence.fullmatch(line):
                fence = None
        elif match := re.match(r'^ {0,3}(`{3,}|~{3,})', line):
            fence = re.compile(r' {0,3}' + match[1] + match[1][0] + '*')
        elif line.startswith('## '):
            yield heading, lines
            heading, lines = line, []
        elif line:
            lines.append(line)
    yield heading, lines


def read_sections(root, name, required, errors):
    try:
        parts = list(sections(root / name))
    except FileNotFoundError:
        errors.append(f'{name}: missing file.')
        return None
    except (OSError, UnicodeError):
        errors.append(f'{name}: cannot read file.')
        return None
    count = sum(heading == required for heading, _ in parts)
    if count != 1:
        errors.append(f'{name}: {"duplicate" if count else "missing"} {required}.')
        return None
    return parts


def status(text):
    # The title may mention a status. The final marker is authoritative.
    markers = STATUS.findall(text)
    return ' '.join(markers[-1].split()) if markers else None


def check_decisions(root, errors):
    parts = read_sections(root, DECISIONS_FILE, INDEX_SECTION, errors)
    if parts is None:
        return
    index, bodies = {}, {}

    def record(entries, key, value, source):
        if key in entries:
            errors.append(f'{DECISIONS_FILE}: duplicate {source} {key}.')
        else:
            entries[key] = value

    for heading, lines in parts:
        if heading == INDEX_SECTION:
            for line in lines:
                if match := ENTRY.match(line):
                    record(index, match[1], status(line), 'index entry')
        elif match := ENTRY.match(heading[3:]):
            # Decider drafts may put a localized status field below the title.
            field = lines[0].partition(':')[2].strip(' *`') if lines else ''
            value = status(heading)
            if STATUS.fullmatch(field):
                value = ' '.join(field.split())
            record(bodies, match[1], value, 'body')

    for key in sorted(index.keys() | bodies.keys()):
        if key not in index:
            errors.append(f'{DECISIONS_FILE}: {key} missing from index.')
        elif key not in bodies:
            errors.append(f'{DECISIONS_FILE}: {key} missing body.')
        elif not index[key]:
            errors.append(f'{DECISIONS_FILE}: {key} missing index status.')
        elif bodies[key] and index[key] != bodies[key]:
            errors.append(f'{DECISIONS_FILE}: {key} index {index[key]}, body {bodies[key]}.')


def pitfall_dates(root, name, section, errors):
    parts = read_sections(root, name, section, errors)
    if parts is None:
        return None
    counts = Counter()
    for line in dict(parts)[section]:
        if match := PITFALL.match(line):
            try:
                date.fromisoformat(match[1])
            except ValueError:
                errors.append(f'{name}: invalid date {match[1]}.')
            else:
                counts[match[1]] += 1
    return counts


def main():
    hook = sys.argv[1:] == ['--hook']
    if sys.argv[1:] and not hook:
        print(f'Usage: {sys.argv[0]} [--hook]', file=sys.stderr)
        return 2
    if hook:
        try:
            data = json.load(sys.stdin)
        except ValueError:
            return 0
        if not isinstance(data, dict) or data.get('stop_hook_active'):
            return 0
    root = Path(__file__).resolve().parents[1]
    errors = []
    check_decisions(root, errors)
    index = pitfall_dates(root, PROGRESS_FILE, PITFALLS_SECTION, errors)
    archive = Counter()
    if index or (root / PROGRESS_ARCHIVE_FILE).exists():
        archive = pitfall_dates(root, PROGRESS_ARCHIVE_FILE, PITFALLS_FULL_SECTION, errors)
    if index is not None and archive is not None:
        for day in sorted(index.keys() | archive.keys()):
            if index[day] != archive[day]:
                errors.append(f'Pitfalls {day}: index {index[day]}, archive {archive[day]}.')
    if not errors:
        return 0
    if hook:
        reason = '\n'.join(errors[:3])
        if len(errors) > 3:
            reason += f' (+{len(errors) - 3} more)'
        print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))
        return 0
    print('\n'.join(errors), file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main())
