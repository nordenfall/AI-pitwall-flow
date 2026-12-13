#!/usr/bin/env python3
"""Require a range for large Read requests."""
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

    reason = (f'{os.path.basename(path)} ({(size + 1023) // 1024} KB) exceeds {LIMIT // 1024} KB. '
              'Search first, then use Read with offset and limit.')
    json.dump({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }}, sys.stdout, ensure_ascii=False)
    return 0

sys.exit(main())
