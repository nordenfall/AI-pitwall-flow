#!/usr/bin/env python3
"""Измеритель окна: один раз за сессию говорит, что бюджет перейдён.

Не сторож. Остальные три хука требуют того, что модель может сделать сама —
взять диапазон, дописать строку индекса. Почистить контекст она не может,
`/clear` набирает человек, поэтому здесь нет отказа и нет запроса разрешения:
механизм — правило «одна подтаска — одна сессия», а это прибор при нём.

Размер берётся из `usage` последней записи assistant в транскрипте — тем же
токенизатором, со всем, что в окне, и сам падает после компактизации.
"""
import glob, json, os, sys, time

BUDGET = {{CONTEXT_BUDGET_TOKENS}}
PROGRESS = "{{PROGRESS_FILE}}"
STALE_SEC = 24 * 3600


def flag_path(session):
    d = os.path.join(os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd(),
                     '.claude', '.budget')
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


def transcript(data):
    p = data.get('transcript_path')
    if p and os.path.isfile(p):
        return p
    session = data.get('session_id') or ''
    hits = glob.glob(os.path.expanduser(f'~/.claude/projects/*/{session}.jsonl')) \
        if session else []
    return hits[0] if hits else None


def tail(path, size):
    """Хвост файла целыми строками: первая после seek почти всегда обрезана."""
    with open(path, 'rb') as f:
        f.seek(0, os.SEEK_END)
        start = max(0, f.tell() - size)
        f.seek(start)
        chunk = f.read()
    lines = chunk.split(b'\n')
    return lines[1:] if start else lines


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
        try:
            if size >= os.path.getsize(path):
                break
        except OSError:
            break
    return None


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    path = flag_path(data.get('session_id') or '')
    sweep(path)
    if os.path.exists(path):
        return 0                      # за сессию говорим один раз
    ctx = context_tokens(data)
    if ctx is None or ctx < BUDGET:
        return 0
    try:
        open(path, 'w').close()
    except OSError:
        pass
    text = (f'Окно сессии: {ctx // 1000}k токенов при бюджете {BUDGET // 1000}k. '
            f'Столько обычно значит, что подтаска не прошла критерий '
            f'атомарности. Выжми выясненное в строку `{PROGRESS}` сейчас, пока '
            f'знание в контексте, и скажи человеку, что пора /clear.')
    json.dump({'hookSpecificOutput': {'hookEventName': 'PostToolUse',
                                      'additionalContext': text},
               'systemMessage': text}, sys.stdout, ensure_ascii=False)
    return 0


sys.exit(main())
