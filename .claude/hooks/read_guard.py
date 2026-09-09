#!/usr/bin/env python3
"""PreToolUse-хук на Read: не пускать чтение большого файла целиком.

Читает файл целиком — значит его содержимое ляжет в контекст и будет
переоплачиваться каждый следующий ход до конца сессии. Просим диапазон.
Пропускает: маленькие файлы, любой вызов с offset/limit, картинки и PDF
(у них диапазона нет), файлы, которых нет на диске.
"""
import json, os, sys

LIMIT = {{BIG_FILE_LIMIT_KB}} * 1024
SKIP_EXT = {{SKIP_EXT_READ}}

def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    if data.get('tool_name') != 'Read':
        return 0
    ti = data.get('tool_input') or {}
    if ti.get('offset') or ti.get('limit') or ti.get('pages'):
        return 0
    path = ti.get('file_path') or ''
    if os.path.splitext(path)[1].lower() in SKIP_EXT:
        return 0
    try:
        size = os.path.getsize(path)
    except OSError:
        return 0
    if size <= LIMIT:
        return 0

    reason = (
        f"Файл {os.path.basename(path)} — {size // 1024} KB, чтение целиком "
        f"осядет в контексте до конца сессии. Нужен диапазон: сначала Grep по "
        f"нужному слову, затем Read с offset/limit вокруг находки. "
        f"Оглавление файла — Bash: grep -n '^#' <путь>. "
        f"Если файл действительно нужен весь — Read с limit побольше."
    )
    json.dump({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }}, sys.stdout, ensure_ascii=False)
    return 0

sys.exit(main())
