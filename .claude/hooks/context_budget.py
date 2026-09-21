#!/usr/bin/env python3
"""Бюджет контекста на сессию по настоящему размеру окна.

read_guard и bash_guard ловят один большой файл. Вниманию же всё равно, одним
куском пришло или десятью: десять чтений по 40 KB проходят обоих сторожей и
разбавляют контекст сильнее, чем одно на 300 KB, которое они ловят.

Размер берётся из `usage` последней записи assistant в транскрипте сессии —
тем же токенизатором, со всем, что в окне, и сам падает после компактизации.
Считать байты ответов инструментов нельзя: счётчик разошёлся бы с реальностью
на первом же сжатии истории и дёргал бы на уже чистом контексте.
"""
import glob, json, os, sys, time

BUDGET = {{CONTEXT_BUDGET_TOKENS}}
GATED = {'Read', 'Bash', 'Grep', 'Glob'}
PROGRESS = "{{PROGRESS_FILE}}"
# Файлы выхода из сессии: без них порог запер бы сам себя — строку прогресса
# перед `/clear` надо чем-то дописать.
EXEMPT = {os.path.basename(PROGRESS), os.path.basename("{{TASKS_FILE}}")}
STALE_SEC = 24 * 3600


def root():
    return os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()


def state_path(session):
    d = os.path.join(root(), '.claude', '.budget')
    os.makedirs(d, exist_ok=True)
    safe = ''.join(c for c in session if c.isalnum() or c in '-_')[:64] or 'default'
    return os.path.join(d, safe)


def sweep(path):
    now = time.time()
    try:
        for name in os.listdir(os.path.dirname(path)):
            p = os.path.join(os.path.dirname(path), name)
            if p != path and now - os.path.getmtime(p) > STALE_SEC:
                os.unlink(p)
    except OSError:
        pass


def load(path):
    try:
        with open(path, encoding='utf-8') as f:
            warned, asked, gate = f.read().split()
        return int(warned), int(asked), int(gate)
    except (OSError, ValueError):
        return 0, 0, BUDGET


def save(path, warned, asked, gate):
    try:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(f'{warned} {asked} {gate}')
    except OSError:
        pass


def transcript(data):
    p = data.get('transcript_path')
    if p and os.path.isfile(p):
        return p
    session = data.get('session_id') or ''
    if not session:
        return None
    hits = glob.glob(os.path.expanduser(f'~/.claude/projects/*/{session}.jsonl'))
    return hits[0] if hits else None


def tail(path, size):
    """Хвост файла целыми строками: первая после seek почти всегда обрезана."""
    with open(path, 'rb') as f:
        f.seek(0, os.SEEK_END)
        start = max(0, f.tell() - size)
        f.seek(start)
        chunk = f.read()
    lines = chunk.split(b'\n')
    if start:
        lines = lines[1:]
    return lines


def amount(v):
    # cache_creation_input_tokens бывает разбивкой по TTL, а не числом.
    if isinstance(v, dict):
        return sum(x for x in v.values() if isinstance(x, int))
    return v if isinstance(v, int) else 0


def context_tokens(data):
    path = transcript(data)
    if not path:
        return None
    for size in (65536, 524288, 4194304):
        try:
            lines = tail(path, size)
        except OSError:
            return None
        for raw in reversed(lines):
            if b'"usage"' not in raw:
                continue
            try:
                entry = json.loads(raw)
            except ValueError:
                continue
            usage = (entry.get('message') or {}).get('usage') or entry.get('usage')
            if not isinstance(usage, dict):
                continue
            total = sum(amount(usage.get(k)) for k in (
                'input_tokens', 'cache_creation_input_tokens',
                'cache_read_input_tokens'))
            if total:
                return total
        if size >= os.path.getsize(path):
            break
    return None


def pre(data, path, ctx):
    if data.get('tool_name') not in GATED or ctx is None:
        return
    ti = data.get('tool_input') or {}
    target = ti.get('file_path') or ti.get('path') or ''
    if os.path.basename(target) in EXEMPT:
        return
    warned, asked, gate = load(path)
    if ctx < gate:
        return
    save(path, warned, 1, gate)
    json.dump({'hookSpecificOutput': {
        'hookEventName': 'PreToolUse',
        'permissionDecision': 'ask',
        'permissionDecisionReason': (
            f'В окне {ctx // 1000}k токенов при бюджете {BUDGET // 1000}k. '
            f'Дальше внимание разбавлено настолько, что прочитанное чаще мешает, '
            f'чем помогает. Правильный ход: допиши в `{PROGRESS}` строку — что '
            f'выяснено и где лежит, — и сделай /clear; «Точка входа» в CLAUDE.md '
            f'вернёт в работу за несколько чтений. Работы осталось два-три хода '
            f'— тогда дешевле доделать здесь, подтверди продолжение.')}},
        sys.stdout, ensure_ascii=False)


def post(data, path, ctx):
    if ctx is None:
        return
    warned, asked, gate = load(path)
    # Сторожевой вызов дошёл до конца после спроса — человек разрешил
    # продолжать. Отодвигаем, иначе спрашивали бы каждый ход.
    if asked and data.get('tool_name') in GATED:
        gate, asked = ctx + BUDGET // 2, 0
    out = None
    if not warned and ctx >= BUDGET // 2:
        warned = 1
        text = (f'Контекст сессии: {ctx // 1000}k токенов из {BUDGET // 1000}k '
                f'бюджета. Дальше читать точечнее, разведку — в саб-агента; '
                f'к порогу подойдёт — строка в `{PROGRESS}` и /clear.')
        out = {'hookSpecificOutput': {'hookEventName': 'PostToolUse',
                                      'additionalContext': text},
               'systemMessage': text}
    save(path, warned, asked, gate)
    if out:
        json.dump(out, sys.stdout, ensure_ascii=False)


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    path = state_path(data.get('session_id') or '')
    sweep(path)
    ctx = context_tokens(data)
    if data.get('hook_event_name') == 'PostToolUse':
        post(data, path, ctx)
    else:
        pre(data, path, ctx)
    return 0


sys.exit(main())
