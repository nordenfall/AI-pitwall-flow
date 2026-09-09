#!/usr/bin/env python3
"""Stop-хук: сверяет индексы со своим содержимым.

Ритуал начала сессии читает индексы, а не файлы. Значит забытая строка
в индексе делает запись невидимой: решение есть в файле, но следующая сессия его
не увидит и переизобретёт; грабля описана в архиве, но её не найдёт никто.
Пропуск ловится счётом — строк индекса должно быть ровно столько же, сколько тел.

Опечатку в строке индекса проверка не поймает, только пропуск.
"""
import json, os, re, subprocess, sys

DECISIONS_FILE = "{{DECISIONS_FILE}}"
PROGRESS_FILE = "{{PROGRESS_FILE}}"
PROGRESS_ARCHIVE_FILE = "{{PROGRESS_ARCHIVE_FILE}}"
INDEX_SECTION = "{{INDEX_SECTION}}"
PITFALLS_SECTION = "{{PITFALLS_SECTION}}"
PITFALLS_FULL_SECTION = "{{PITFALLS_FULL_SECTION}}"
DECISION_PREFIX = "{{DECISION_PREFIX}}"

# Тело решения — заголовок второго уровня с номером, строка индекса — тот же
# номер с начала строки. Обе формы заданы шапкой файла решений.
DECISION_BODY_RE = r"^## " + re.escape(DECISION_PREFIX) + r"\d+"
DECISION_INDEX_RE = r"^" + re.escape(DECISION_PREFIX) + r"\d+"
# Строка грабли начинается с даты в формате YYYY-MM-DD (шапка файла прогресса).
PITFALL_ROW_RE = r"^\d{4}-\d{2}-\d{2}"


def read(path):
    try:
        with open(path, encoding='utf-8') as f:
            return f.read().split('\n')
    except OSError:
        return None


def decisions(root):
    L = read(os.path.join(root, DECISIONS_FILE))
    if L is None:
        return None
    bodies = sum(1 for l in L if re.match(DECISION_BODY_RE, l))
    rows = inside = 0
    for l in L:
        if l.startswith(INDEX_SECTION):
            inside = 1
            continue
        if inside and re.match(DECISION_BODY_RE, l):
            break
        if inside and re.match(DECISION_INDEX_RE, l):
            rows += 1
    return rows, bodies


def rakes(root):
    L = read(os.path.join(root, PROGRESS_FILE))
    A = read(os.path.join(root, PROGRESS_ARCHIVE_FILE))
    if L is None or A is None:
        return None
    rows = inside = 0
    for l in L:
        if l.startswith(PITFALLS_SECTION):
            inside = 1
            continue
        if inside and l.startswith('## '):
            break
        if inside and re.match(PITFALL_ROW_RE, l):
            rows += 1
    full = inside = 0
    for l in A:
        if l.startswith(PITFALLS_FULL_SECTION):
            inside = 1
            continue
        if inside and l.startswith('## '):
            break                     # секция кончилась, дальше чужие записи
        if inside and re.match(PITFALL_ROW_RE, l):
            full += 1
    return rows, full


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    if data.get('stop_hook_active'):
        return 0                      # уже отработал в этой остановке, не зацикливаться
    root = data.get('cwd') or os.getcwd()
    try:
        root = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=root,
                              capture_output=True, text=True, timeout=5
                              ).stdout.strip() or root
    except Exception:
        pass

    bad = []
    d = decisions(root)
    if d and d[0] != d[1]:
        bad.append(f"{DECISIONS_FILE}: в `{INDEX_SECTION}` {d[0]} строк, а решений в файле "
                   f"{d[1]}. Пропущенное решение для следующей сессии не существует "
                   f"— она прочитает индекс и переизобретёт его.")
    r = rakes(root)
    if r and r[0] != r[1]:
        bad.append(f"Грабли: в `{PROGRESS_FILE}` {r[0]} строк индекса, полных разборов "
                   f"в `{PROGRESS_ARCHIVE_FILE}` {r[1]}. Грабля без строки индекса не "
                   f"найдётся никогда — архив ритуалом не читается.")
    if not bad:
        return 0

    json.dump({"decision": "block",
               "reason": "Индекс разошёлся с содержимым.\n" + "\n".join(bad) +
                         "\nДописать недостающее и продолжить."},
              sys.stdout, ensure_ascii=False)
    return 0


sys.exit(main())
