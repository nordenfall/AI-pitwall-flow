#!/usr/bin/env bash
#
# Подстановка плейсхолдеров харнесса в целевой репозиторий.
#
#   ./init.sh --target /path/to/repo                 # интерактивно
#   ./init.sh --target /path/to/repo --values v.env  # из файла KEY=значение
#   ./init.sh --target /path/to/repo --dry-run       # показать, что будет создано
#
# Многострочное значение вводится как `@путь/к/файлу` — содержимое файла
# подставляется целиком. Файл значений на выходе пишется в
# <target>/.harness.values, повторный запуск читает его.
#
# После подстановки скрипт проверяет, что незаполненных плейсхолдеров
# не осталось ни в содержимом файлов, ни в их именах. Осталось — ненулевой код.

set -euo pipefail

HARNESS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET=""
VALUES_FILE=""
DRY_RUN=0

# Файлы самого харнесса, не переносятся в проект.
META_FILES="HARNESS.md placeholders.md CUSTOMIZE.md init.sh harness.values.example .harness.values"

# Плейсхолдеры, которым пустое значение разрешено.
OPTIONAL_KEYS="PROXY_COMMAND PROXY_READ_SUBCOMMAND EXECUTOR_1_EXTRA_STOP_TOPICS EXECUTOR_2_EXTRA_STOP_TOPICS EXECUTOR_3_EXTRA_STOP_TOPICS EXECUTOR_1_BASH_EXTRA EXECUTOR_2_BASH_EXTRA EXECUTOR_3_BASH_EXTRA"

while [ "$#" -gt 0 ]; do
  case "$1" in
    --target) TARGET="${2:-}"; shift 2 ;;
    --values) VALUES_FILE="${2:-}"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) sed -n '2,20p' "$0"; exit 0 ;;
    *) echo "неизвестный аргумент: $1" >&2; exit 2 ;;
  esac
done

if [ -z "$TARGET" ]; then
  echo "не задан --target <каталог репозитория>" >&2
  exit 2
fi
mkdir -p "$TARGET"
TARGET="$(cd "$TARGET" && pwd)"

if [ "$TARGET" = "$HARNESS_DIR" ]; then
  echo "--target совпадает с каталогом харнесса; укажи другой каталог" >&2
  exit 2
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# --- список плейсхолдеров: из содержимого файлов и из их имён -----------------
KEYS="$(
  {
    cd "$HARNESS_DIR"
    find . -path ./.git -prune -o -type f ! -name '.harness.values' -print0 |
      while IFS= read -r -d '' f; do
        skip=0
        for m in $META_FILES; do [ "./$m" = "$f" ] && skip=1; done
        [ "$skip" = 1 ] && continue
        grep -ohE '\{\{[A-Z0-9_]+\}\}' "$f" || true
        printf '%s\n' "$f" | grep -ohE '\{\{[A-Z0-9_]+\}\}' || true
      done
  } | tr -d '{}' | sort -u
)"

if [ -z "$KEYS" ]; then
  echo "плейсхолдеров не найдено — нечего подставлять" >&2
  exit 1
fi

# --- сбор значений -----------------------------------------------------------
VALUES_DIR="$TMP/values"
mkdir -p "$VALUES_DIR"

load_values_file() {
  local file="$1" line key val src base
  [ -r "$file" ] || return 0
  base="$(cd "$(dirname "$file")" && pwd)"
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in ''|'#'*) continue ;; esac
    key="${line%%=*}"
    val="${line#*=}"
    case "$key" in *[!A-Z0-9_]*) continue ;; esac
    if [ "${val:0:1}" = "@" ]; then
      src="${val:1}"
      # Ссылка относительная — искать рядом с самим файлом значений, а не в
      # текущем каталоге: иначе переезд репозитория рвёт повторный прогон.
      if [ "${src:0:1}" != "/" ] && [ -f "$base/$src" ]; then
        src="$base/$src"
      fi
      [ -f "$src" ] || { echo "нет файла значения: $src" >&2; exit 2; }
      cp "$src" "$VALUES_DIR/$key"
    else
      printf '%s' "$val" > "$VALUES_DIR/$key"
    fi
  done < "$file"
}

[ -n "$VALUES_FILE" ] && load_values_file "$VALUES_FILE"
load_values_file "$TARGET/.harness.values"

is_optional() {
  for k in $OPTIONAL_KEYS; do [ "$k" = "$1" ] && return 0; done
  return 1
}

for key in $KEYS; do
  [ -f "$VALUES_DIR/$key" ] && continue
  if [ ! -t 0 ]; then
    echo "нет значения для $key, а ввод неинтерактивен" >&2
    exit 1
  fi
  while :; do
    if is_optional "$key"; then
      printf '%s (можно пусто; @файл — вставить содержимое): ' "$key" >&2
    else
      printf '%s (@файл — вставить содержимое): ' "$key" >&2
    fi
    IFS= read -r answer || answer=""
    if [ "${answer:0:1}" = "@" ]; then
      src="${answer:1}"
      if [ ! -f "$src" ]; then echo "нет такого файла: $src" >&2; continue; fi
      cp "$src" "$VALUES_DIR/$key"
      break
    fi
    if [ -z "$answer" ] && ! is_optional "$key"; then
      echo "значение обязательно" >&2
      continue
    fi
    printf '%s' "$answer" > "$VALUES_DIR/$key"
    break
  done
done

# --- подстановка -------------------------------------------------------------
HARNESS_DIR="$HARNESS_DIR" TARGET="$TARGET" VALUES_DIR="$VALUES_DIR" \
META_FILES="$META_FILES" DRY_RUN="$DRY_RUN" python3 - <<'PY'
import os, re, shutil, sys

harness = os.environ['HARNESS_DIR']
target = os.environ['TARGET']
values_dir = os.environ['VALUES_DIR']
meta = set(os.environ['META_FILES'].split())
dry = os.environ['DRY_RUN'] == '1'

values = {}
for k in os.listdir(values_dir):
    with open(os.path.join(values_dir, k), encoding='utf-8') as f:
        values[k] = f.read().rstrip('\n')

PH = re.compile(r'\{\{([A-Z0-9_]+)\}\}')


def subst(text):
    return PH.sub(lambda m: values.get(m.group(1), m.group(0)), text)


written, skipped = [], []
for root, dirs, files in os.walk(harness):
    dirs[:] = [d for d in dirs if d != '.git']
    for name in files:
        src = os.path.join(root, name)
        rel = os.path.relpath(src, harness)
        if rel in meta or rel == '.harness.values':
            continue
        dst = os.path.join(target, subst(rel))
        try:
            with open(src, encoding='utf-8') as f:
                body = f.read()
        except UnicodeDecodeError:
            skipped.append(rel)
            continue
        body = subst(body)
        if dry:
            written.append(os.path.relpath(dst, target))
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, 'w', encoding='utf-8') as f:
            f.write(body)
        shutil.copymode(src, dst)
        written.append(os.path.relpath(dst, target))

GOAL_STUB = """# Цели

Состав работ и критерии приёмки. Каждый критерий — с проверкой, дающей да/нет.

Файл подтягивается в постоянный контекст директивой `@` из `CLAUDE.md`, поэтому
он маленький: он в контексте всегда.

## Что делаем

## Критерии приёмки
"""

# `CLAUDE.md` импортирует файл целей директивой `@`, а заводится он в проекте.
# Без заглушки в постоянном контексте до шага 5 чеклиста висит битый импорт.
goal = values.get('GOAL_FILE', '').strip()
if goal:
    gp = os.path.join(target, goal)
    if dry:
        if not os.path.exists(gp):
            written.append(goal + '  (заглушка)')
    elif not os.path.exists(gp):
        os.makedirs(os.path.dirname(gp) or target, exist_ok=True)
        with open(gp, 'w', encoding='utf-8') as f:
            f.write(GOAL_STUB)
        print(goal + '  (заглушка, наполнить по CUSTOMIZE.md шаг 5)')

for p in sorted(written):
    print(('[dry-run] ' if dry else '') + p)
for p in sorted(skipped):
    print('пропущен (не текст): ' + p, file=sys.stderr)

if dry:
    sys.exit(0)

# --- проверка: незаполненных плейсхолдеров не осталось ------------------------
left = []
for rel in written:
    path = os.path.join(target, rel)
    if PH.search(rel):
        left.append(f'{rel}: незаполнено в имени файла')
    with open(path, encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            for m in PH.finditer(line):
                left.append(f'{rel}:{i}: {m.group(0)}')

if left:
    print('\nОсталось незаполненное:', file=sys.stderr)
    for l in left:
        print('  ' + l, file=sys.stderr)
    sys.exit(1)

print('\nПлейсхолдеров не осталось.')
PY

# --- сохранить значения для повторного запуска -------------------------------
if [ "$DRY_RUN" = "0" ]; then
  {
    echo "# значения подстановки, записаны init.sh"
    for key in $KEYS; do
      if [ "$(wc -l < "$VALUES_DIR/$key")" -gt 0 ]; then
        cp "$VALUES_DIR/$key" "$TARGET/.harness-value-$key.txt"
        echo "$key=@.harness-value-$key.txt"
      else
        echo "$key=$(cat "$VALUES_DIR/$key")"
      fi
    done
  } > "$TARGET/.harness.values"
  echo "значения сохранены: $TARGET/.harness.values"
fi
