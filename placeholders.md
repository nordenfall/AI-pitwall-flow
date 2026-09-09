# Плейсхолдеры

Каждый плейсхолдер вида `{{ИМЯ}}` подставляется скриптом `init.sh` — в
содержимом файлов и в именах файлов. Значений по умолчанию нет: пустое
значение допустимо только там, где это отмечено явно.

Тип значения:

- **строка** — одна строка текста;
- **блок** — несколько строк (в `init.sh` вводится как `@путь/к/файлу`);
- **код** — вставляется в исходник и обязан быть синтаксически верным.

Примеры даны для двух стеков: **Python + uv** и **Node + pnpm**. Это примеры
формы, а не рекомендация.

## Проект

| Плейсхолдер | Что подставлять | Python + uv | Node + pnpm |
|---|---|---|---|
| `PROJECT_NAME` | имя репозитория, строка | `acme-billing` | `acme-portal` |
| `PROJECT_CONTEXT` | блок: что за продукт и из чего состоит. Идёт в промпт каждого агента | абзац о продукте | абзац о продукте |
| `PROD_ENVIRONMENT` | блок: описание контура, куда попадает правка. Нет живого контура — написать это явно | «Контур живой: боевой стенд под TLS, настоящие данные.» | то же |
| `GOAL_FILE` | путь к файлу целей и критериев приёмки, подтягивается директивой `@` | `docs/goal.md` | `docs/goal.md` |
| `STACK` | строка: стек одной строкой для шапки `CLAUDE.md` | `Python · Django · SQLite` | `Node · Fastify · MySQL` |
| `STACK_DECISION_ID` | номер решения, зафиксировавшего стек | `TECH-1` | `ADR-1` |

## Файлы состояния

Имена этих файлов подставляются и в текст, и в имена самих шаблонов.

| Плейсхолдер | Что подставлять | Python + uv | Node + pnpm |
|---|---|---|---|
| `TASKS_FILE` | план работ | `TASKS.md` | `TASKS.md` |
| `TASKS_ARCHIVE_FILE` | архив плана | `TASKS-archive.md` | `TASKS-archive.md` |
| `PROGRESS_FILE` | append-only лог фактов | `PROGRESS.md` | `PROGRESS.md` |
| `PROGRESS_ARCHIVE_FILE` | архив лога и полные разборы граблей | `PROGRESS-archive.md` | `PROGRESS-archive.md` |
| `DECISIONS_FILE` | решения | `DECISIONS.md` | `DECISIONS.md` |
| `DECISIONS_ARCHIVE_FILE` | архив решений; путь может содержать каталог | `docs/decisions-archive.md` | `docs/decisions-archive.md` |
| `DOCS_DIR` | каталог документации, агентам только на чтение | `docs` | `docs` |

## Разделы и маркеры

| Плейсхолдер | Что подставлять | Python + uv | Node + pnpm |
|---|---|---|---|
| `ACTIVE_SECTION` | заголовок раздела активной работы в плане | `## Active` | `## Active` |
| `INDEX_SECTION` | заголовок индекса решений | `## Индекс` | `## Index` |
| `PITFALLS_SECTION` | заголовок раздела граблей в логе | `## Грабли` | `## Pitfalls` |
| `PITFALLS_FULL_SECTION` | заголовок раздела полных разборов в архиве | `## Грабли — полные разборы` | `## Pitfalls — full` |
| `DECISION_PREFIX` | префикс номера решения; из него хук выводит обе регулярки | `D-` | `ADR-` |
| `QUESTION_PREFIX` | префикс номера открытого вопроса | `Q` | `Q` |
| `ASSUMPTION_MARKER` | маркер допущения рядом с кодом | `ASSUMPTION(<ID задачи>)` | `ASSUMPTION(<taskId>)` |
| `SUBTASK_ID_EXAMPLE` | пример нумерации подтасок | `B3.1` | `API-3.1` |

## Хуки

| Плейсхолдер | Что подставлять | Python + uv | Node + pnpm |
|---|---|---|---|
| `HOOK_RUNNER` | чем запускать хуки | `python3` | `python3` |
| `BIG_FILE_LIMIT_KB` | код: порог в килобайтах, целое число | `50` | `50` |
| `SKIP_EXT_READ` | код: множество расширений, которым диапазон не нужен | `{'.png', '.jpg', '.pdf'}` | `{'.png', '.jpg', '.pdf'}` |
| `SKIP_EXT_BASH` | код: то же плюс архивы и медиа | `{'.png', '.pdf', '.zip', '.whl'}` | `{'.png', '.pdf', '.zip', '.tgz'}` |
| `DUMP_COMMANDS` | код: множество команд, вываливающих файл целиком | `{'cat', 'less', 'more'}` | `{'cat', 'less', 'bat'}` |
| `PROXY_COMMAND` | обёртка, переписывающая команды вывода. Прокси нет — пустая строка | пусто | пусто |
| `PROXY_READ_SUBCOMMAND` | подкоманда чтения у обёртки. Пусто, если `PROXY_COMMAND` пуст | пусто | пусто |

## Команды

| Плейсхолдер | Что подставлять | Python + uv | Node + pnpm |
|---|---|---|---|
| `TEST_COMMAND` | единственная разрешённая форма прогона тестов | `./scripts/test.sh` | `./scripts/test.sh` |
| `LINT_COMMAND` | единственная разрешённая форма прогона линтеров | `./scripts/lint.sh` | `./scripts/lint.sh` |
| `TEST_INVOCATION` | код: сам вызов внутри `test.sh`. Обязан использовать `${RUNNER_ARGS}` и не содержать пайпа | `uv run pytest ${RUNNER_ARGS}` | `pnpm vitest run ${RUNNER_ARGS}` |
| `TEST_DEFAULT_ARGS` | аргументы прогонщика без параметров | `-q` | `--reporter=dot` |
| `LINT_CHECK_INVOCATION` | код: проверка без правки | `uv run ruff check .` | `pnpm lint` |
| `LINT_FIX_INVOCATION` | код: автоправка | `uv run ruff check --fix .` | `pnpm lint --fix` |
| `RUN_ENV` | как поднимается среда локально одной командой | `docker compose up` | `docker compose up` |
| `BASH_ALLOWED` | что агенту можно в Bash | `тесты, линтеры, проверка версий, ls/find/grep` | то же |
| `BASH_FORBIDDEN` | что агенту нельзя | `поднятие среды, миграции, установка пакетов, удаление файлов, сетевые запросы` | то же |

## Агенты

| Плейсхолдер | Что подставлять | Python + uv | Node + pnpm |
|---|---|---|---|
| `MODEL_HIGH` | модель туда, где ошибка размножается и всплывает поздно | `opus` | `opus` |
| `MODEL_LOW` | модель туда, где работа механическая | `sonnet` | `sonnet` |
| `AGENT_TOOLS_READONLY` | набор инструментов решающего агента | `Read, Grep, Glob, WebSearch` | то же |
| `DOCS_MCP` | чем проверяются версии и API библиотек | `MCP-сервер документации` | то же |
| `STOP_TOPICS` | блок: перечень тем, которые агент не предлагает | список тем | список тем |
| `DECIDER_AGENT` | имя решающего агента; оно же имя файла | `solution-architect` | `solution-architect` |
| `DECIDER_DESCRIPTION` | строка `description` во фронт-маттере | по чему Claude выбирает агента | то же |
| `DECIDER_INPUT_FALLBACK` | блок: таблица «чего нет в задании → что открыть» | таблица из двух колонок | то же |
| `DECIDER_OPEN_CHOICES` | блок: перечень незакрытых выборов | список пунктов | список пунктов |
| `EXECUTOR_N_NAME` | имя агента-исполнителя N (N = 1..3); оно же имя файла | `backend-architect` | `api-developer` |
| `EXECUTOR_N_DESCRIPTION` | строка `description` во фронт-маттере | — | — |
| `EXECUTOR_N_MODEL` | модель этого агента | `opus` | `sonnet` |
| `EXECUTOR_N_TOOLS` | набор инструментов | `Write, Read, Edit, Grep, Glob, Bash` | то же |
| `EXECUTOR_N_ROLE_LINE` | первая фраза промпта: кто он и что не делает | — | — |
| `EXECUTOR_N_SCOPE` | строка: его часть работы | `модель данных, миграции, API` | `HTTP-слой и схемы` |
| `EXECUTOR_N_INPUT_FALLBACK` | блок: таблица отката | — | — |
| `EXECUTOR_N_STACK` | блок: его часть стека, дословно из решения | — | — |
| `EXECUTOR_N_IRREVERSIBLE` | блок: перечень необратимого | — | — |
| `EXECUTOR_N_DUTIES` | блок: что делать | — | — |
| `EXECUTOR_N_WRITE_ALLOWED` | строка: что ему можно писать | `исходники, миграции, тесты` | `исходники, тесты` |
| `EXECUTOR_N_EXTRA_STOP_TOPICS` | блок: дополнительные стоп-темы. Нет — пустая строка | пусто | пусто |
| `EXECUTOR_N_BASH_EXTRA` | блок: особые правила Bash. Нет — пустая строка | `Тесты гонять только через ./scripts/test.sh` | пусто |
| `AGENT_OWNERSHIP_TABLE` | блок: таблица «агент · задачи · пишет код · модель» | — | — |
| `AGENT_ROUTING_TABLE` | блок: таблица «ситуация → агент» для `CLAUDE.md` | — | — |
| `MODEL_ASSIGNMENT_RATIONALE` | блок: почему каждому агенту такая модель | — | — |

## Прочее

| Плейсхолдер | Что подставлять | Python + uv | Node + pnpm |
|---|---|---|---|
| `COMMENT_MAX_LINES` | предел длины комментария в коде | `2` | `2` |
| `REPORT_LANG` | язык отчётов агентов | `русский` | `English` |
| `MARKER_LANG` | язык маркеров в коде | `английский` | `English` |
| `HEAVY_DOCS_RULE` | блок: какие доки дороги и как их читать | `Большие доки — только Grep.` | то же |
| `REFERENCE_DOCS_TABLE` | блок: таблица «файл · когда читать» | таблица | таблица |
| `MCP_NOTE` | строка: что подключено через MCP | `Ничего не подключено.` | то же |
| `CI_RUNNER` | образ раннера CI | `ubuntu-latest` | `ubuntu-latest` |
| `CI_SETUP_STEPS` | блок: шаги подготовки окружения в CI, с отступом в 6 пробелов | `- uses: actions/setup-python@v5` | `- uses: actions/setup-node@v4` |
