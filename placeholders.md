# Плейсхолдеры

Каждый плейсхолдер вида `{{ИМЯ}}` подставляется скриптом `init.sh` — в
содержимом файлов и в именах файлов. Список полей для выбранной комбинации печатает `init.sh --list-keys`.
Пустое значение допустимо там, где это указано в таблицах.

Правила для агентов, описания ролей и условия делегирования пиши кратко
на английском. Сохраняй исходные пути, команды, цитаты из решений, названия
разделов и данные проекта. Новые записи в файлах проекта веди на языке
текущего диалога. При смене языка сохраняй историю и существующие заголовки.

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
| `GOAL_FILE` | путь к файлу целей и критериев приёмки профиля product | `docs/goal.md` | `docs/goal.md` |
| `STACK` | строка: стек одной строкой для шапки `AGENTS.md` | `Python · Django · SQLite` | `Node · Fastify · MySQL` |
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
| `PLAN_FILE` | план и журнал в одном файле профиля light | `PLAN.md` | `PLAN.md` |
| `DOCS_DIR` | каталог документации, агентам только на чтение | `docs` | `docs` |

## Разделы и маркеры

| Плейсхолдер | Что подставлять | Python + uv | Node + pnpm |
|---|---|---|---|
| `LOG_SECTION` | заголовок журнала фактов профиля light | `## Лог` | `## Log` |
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
| `CONTEXT_BUDGET_TOKENS` | только Claude Code с product, целое число: порог входного контекста по `usage` транскрипта для напоминания сохранить точку продолжения | `120000` | `120000` |
| `SKIP_EXT_READ` | только Claude Code, код: множество расширений, которым диапазон не нужен | `{'.png', '.jpg', '.pdf'}` | `{'.png', '.jpg', '.pdf'}` |
| `SKIP_EXT_BASH` | код: то же плюс архивы и медиа | `{'.png', '.pdf', '.zip', '.whl'}` | `{'.png', '.pdf', '.zip', '.tgz'}` |
| `DUMP_COMMANDS` | код: множество команд, вываливающих файл целиком | `{'cat', 'less', 'more'}` | `{'cat', 'less', 'bat'}` |
| `PROXY_COMMAND` | обёртка, переписывающая команды вывода. Прокси нет — пустая строка | пусто | пусто |
| `PROXY_READ_SUBCOMMAND` | подкоманда чтения у обёртки. Пусто, если `PROXY_COMMAND` пуст | пусто | пусто |

## Команды

| Плейсхолдер | Что подставлять | Python + uv | Node + pnpm |
|---|---|---|---|
| `TEST_COMMAND` | единственная разрешённая форма прогона тестов | `./scripts/test.sh` | `./scripts/test.sh` |
| `LINT_COMMAND` | единственная разрешённая форма прогона линтеров | `./scripts/lint.sh` | `./scripts/lint.sh` |
| `TEST_INVOCATION` | код: вызов прогонщика с аргументами через `"$@"`, без пайпа | `uv run pytest "$@"` | `pnpm vitest run "$@"` |
| `TEST_DEFAULT_ARGS` | аргументы прогонщика без параметров, можно оставить пустым | `-q` | `--reporter=dot` |
| `LINT_CHECK_INVOCATION` | код: проверка без правки | `uv run ruff check .` | `pnpm lint` |
| `LINT_FIX_INVOCATION` | код: автоправка | `uv run ruff check --fix .` | `pnpm lint --fix` |
| `RUN_ENV` | как поднимается среда локально одной командой | `docker compose up` | `docker compose up` |
| `BASH_ALLOWED` | что агенту можно в Bash | `тесты, линтеры, проверка версий, ls/find/grep` | то же |
| `BASH_FORBIDDEN` | что агенту нельзя | `поднятие среды, миграции, установка пакетов, удаление файлов, сетевые запросы` | то же |

## Агенты

Общие поля описывают роль и порядок работы. Поля моделей и инструментов
Claude Code читаются при `--agent claude` или `--agent both`. Для ролей Codex модель и effort задаются независимо. Пустое поле
оставляет выбор настройкам Codex. Модель главного треда выбирается в сессии. Правила записи и
команд в промптах Codex действуют как инструкции агенту. Разрешения
инструментов определяются настройками сессии Codex.

В `product` есть два исполнителя (N = 1 или 2).
Имена `verifier` и `reviewer` заняты отдельными ролями. Укажи их
в таблицах маршрутизации и полномочий. Обе роли только проверяют. В Claude
они используют `AGENT_TOOLS_READONLY` и соответственно `MODEL_LOW` и `MODEL_HIGH`.
В Codex `--list-keys` для `product` включает [значения по умолчанию](WORKFLOW.md).
Пропущенный параметр берётся из сохранённых значений или из этих настроек.
Явно пустой параметр не записывается в TOML роли.

| Плейсхолдер | Что подставлять | Python + uv | Node + pnpm |
|---|---|---|---|
| `AGENT_NAME`, `AGENT_DESCRIPTION`, `AGENT_ROLE_LINE` | имя, описание и первая строка промпта единственного исполнителя профиля light | `fixer`, `Fix failing code against tests.`, `Fix code within the assigned scope.` | то же |
| `AGENT_MODEL`, `AGENT_TOOLS` | модель и список инструментов исполнителя light в Claude Code | `sonnet`, `Write, Read, Edit, Grep, Glob, Bash` | то же |
| `CODEX_AGENT_MODEL` | модель исполнителя light в Codex, можно оставить пустым | пусто | пусто |
| `CODEX_DECIDER_MODEL`, `CODEX_EXECUTOR_N_MODEL` | модели решающего и исполнителей product в Codex, можно оставить пустыми | пусто | пусто |
| `CODEX_VERIFIER_MODEL`, `CODEX_REVIEWER_MODEL` | модели для направленной проверки и независимого ревью | `gpt-6.2-sol`, `gpt-6.3-astra` | то же |
| `CODEX_VERIFIER_REASONING_EFFORT`, `CODEX_REVIEWER_REASONING_EFFORT` | effort этих ролей | `high`, `high` | то же |
| `CODEX_AGENT_REASONING_EFFORT` | effort исполнителя light в Codex | `high` | пусто |
| `CODEX_DECIDER_REASONING_EFFORT`, `CODEX_EXECUTOR_N_REASONING_EFFORT` | effort решающего или исполнителя product. Выбирай уровень, доступный модели в клиенте Codex | `high` | пусто |
| `MODEL_HIGH` | модель туда, где ошибка размножается и всплывает поздно | `opus` | `opus` |
| `MODEL_LOW` | модель туда, где работа механическая | `sonnet` | `sonnet` |
| `AGENT_TOOLS_READONLY` | набор инструментов решающего агента | `Read, Grep, Glob, WebSearch` | то же |
| `DOCS_MCP` | чем проверяются версии и API библиотек | `MCP-сервер документации` | то же |
| `STOP_TOPICS` | блок: перечень тем, которые агент не предлагает | список тем | список тем |
| `DECIDER_AGENT` | имя решающего агента; оно же имя файла | `solution-architect` | `solution-architect` |
| `DECIDER_DESCRIPTION` | строка `description` во фронт-маттере | по чему Claude выбирает агента | то же |
| `DECIDER_INPUT_FALLBACK` | блок: таблица «чего нет в задании → что открыть» | таблица из двух колонок | то же |
| `DECIDER_OPEN_CHOICES` | блок: перечень незакрытых выборов | список пунктов | список пунктов |
| `EXECUTOR_N_NAME` | имя агента-исполнителя N (N = 1 или 2); оно же имя файла | `backend-architect` | `api-developer` |
| `EXECUTOR_N_DESCRIPTION` | строка `description` во фронт-маттере. **По ней Claude выбирает, кому делегировать** — писать конкретно, через дело, а не через должность | `Implement models, migrations and data access after schema approval.` | `Implement HTTP routes, request schemas and validation.` |
| `EXECUTOR_N_MODEL` | модель этого агента | `opus` | `sonnet` |
| `EXECUTOR_N_TOOLS` | набор инструментов | `Write, Read, Edit, Grep, Glob, Bash` | то же |
| `EXECUTOR_N_ROLE_LINE` | первая фраза промпта: кто он и что не делает | `Implement backend only. Leave technology choices and frontend unchanged.` | `Implement HTTP only. Leave database schema and migrations unchanged.` |
| `EXECUTOR_N_SCOPE` | строка: его часть работы | `data model, migrations, API` | `HTTP routes and schemas` |
| `EXECUTOR_N_INPUT_FALLBACK` | блок: таблица «чего нет в задании → что открыть». Только то, что нужно этому агенту | `missing contract → openapi.yaml · missing example → nearest working module` | то же |
| `EXECUTOR_N_STACK` | блок: его часть стека, дословно из решения. Не пересказывать — расхождение с `DECISIONS_FILE` агент не заметит | `Python 3.12 · SQLAlchemy 2 · Alembic · SQLite` | `Node 22 · Fastify 5 · Zod` |
| `EXECUTOR_N_IRREVERSIBLE` | блок: перечень необратимого — агент это **предлагает, а не применяет**. Граница безопасности: пусто или невпопад значит, что применит | `editing or deleting applied migrations, changing production schemas, dropping tables` | `breaking API contracts, removing response fields, changing error codes` |
| `EXECUTOR_N_DUTIES` | блок: что делать, по пунктам — порядок работы и чем проверяет себя | `список пунктов: где заводить модель, как писать миграцию, каким тестом крыть` | `список пунктов: где маршрут, где схема, каким тестом крыть` |
| `EXECUTOR_N_WRITE_ALLOWED` | строка: что ему можно писать | `source, migrations, tests` | `source and tests` |
| `EXECUTOR_N_EXTRA_STOP_TOPICS` | блок: дополнительные стоп-темы. Нет — пустая строка | пусто | пусто |
| `EXECUTOR_N_BASH_EXTRA` | блок: особые правила Bash. Нет — пустая строка | `Run tests only via ./scripts/test.sh` | пусто |
| `AGENT_OWNERSHIP_TABLE` | блок: таблица «агент · задачи · пишет код · модель» | — | — |
| `AGENT_ROUTING_TABLE` | блок: таблица «ситуация → агент» для скилла `product-workflow` | — | — |
| `MODEL_ASSIGNMENT_RATIONALE` | блок: почему каждому агенту такая модель | — | — |

## Прочее

| Плейсхолдер | Что подставлять | Python + uv | Node + pnpm |
|---|---|---|---|
| `COMMENT_MAX_LINES` | предел длины комментария в коде | `2` | `2` |
| `REPORT_LANG` | Пустое поле или пропуск — язык текущего диалога. Явное значение задаёт только язык отчётов субагентов. | пусто | пусто |
| `MARKER_LANG` | язык маркеров в коде | `английский` | `English` |
| `HEAVY_DOCS_RULE` | блок: какие доки дороги и как их читать | `Большие доки — только Grep.` | то же |
| `REFERENCE_DOCS_TABLE` | блок: таблица «файл · когда читать» | таблица | таблица |
| `MCP_NOTE` | строка: что подключено через MCP | `Ничего не подключено.` | то же |

Старые значения `TEST_INVOCATION` с `${RUNNER_ARGS}` поддерживаются для
совместимости. Для новых проектов используй `"$@"`.
