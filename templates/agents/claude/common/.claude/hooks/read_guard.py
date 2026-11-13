#!/usr/bin/env python3
"""PreToolUse-хук на Read: не пускать чтение большого файла целиком.

Дело не в деньгах: постоянный префикс кэшируется и стоит десятую часть входа.
Дело во внимании — нужный факт в раздутом контексте находится хуже, и цена
промаха здесь «неверный ответ», а не «лишние токены». Просим диапазон.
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
        f"Файл {os.path.basename(path)} — {size // 1024} KB. Целиком он разбавит "
        f"контекст на весь остаток сессии, и платишь ты за это не токенами, "
        f"а точностью: нужный факт среди лишнего находится хуже. "
        f"Нужен диапазон: сначала Grep по нужному слову, затем Read с "
        f"offset/limit вокруг находки. Оглавление файла — Bash: "
        f"grep -n '^#' <путь>. Файл действительно нужен весь — Read с limit "
        f"побольше, но тогда это осознанная трата, а не побочная."
    )
    json.dump({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }}, sys.stdout, ensure_ascii=False)
    return 0

sys.exit(main())
