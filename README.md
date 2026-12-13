# HARNESS для Codex и Claude Code

HARNESS устанавливает в проект общие правила работы, роли и файлы состояния.
Агенты получают краткие инструкции на английском. По умолчанию они общаются
с пользователем и ведут план, прогресс и решения на русском.

## Быстрый старт

Потребуются Bash и Python 3.9+ в Linux или macOS. Для проектных хуков Codex
в целевом каталоге нужен Git.

1. Открой этот репозиторий в Codex или Claude Code. Целевой проект должен
   находиться в отдельном каталоге. Подойдёт пустая папка или существующий проект.
2. В чате Codex выполни первую команду, в Claude Code — вторую.

   ```text
   $setup-harness --target "/path/to/project" --agent both --profile product
   /setup-harness --target "/path/to/project" --agent both --profile product
   ```

   Для одного клиента замени `both` на `codex` или `claude`. Выбери `light`
   для одной задачи с чеклистом или `product` для эпиков, прогресса и журнала решений.

3. Проверь цели и критерии приёмки. Установочный скилл ищет PRD или спецификацию,
   затем нужные разделы README. В `product` он заполняет новый файл целей,
   в `light` — новый план. Явный источник можно указать через
   `--product-doc "docs/Product Brief.md"`. Путь задаётся относительно `--target`
   или целиком. Флаг `--context7` подключает MCP-сервер Context7.

## Как распределяется работа

В [профиле product](WORKFLOW.md) главный агент сам выполняет небольшие правки.
Для крупной задачи он может привлечь одного или двух исполнителей. По оставшемуся
риску выбирает точечную проверку или независимое ревью.

![Выбор агентов и проверок](workflow.svg)

## Настройки Codex

Для основной сессии рекомендуем GPT-6.3 Astra с усилием `high`. Установщик
сохраняет выбор пользователя. Настройки субагентов можно указать в запросе.

```text
$setup-harness --target "/path/to/project" --agent codex --profile product
Для verifier используй GPT-6.2 Sol с усилием medium.
```

При установке из терминала сгенерируй файл параметров.

```bash
./init.sh --agent codex --profile product --list-keys > my.values
```

Заполни поля проекта и укажи разные области ответственности двух исполнителей.
Для каждой роли можно отдельно изменить модель и effort. В `product` установщик
предлагает следующие значения.

```ini
CODEX_EXECUTOR_1_MODEL=gpt-6.2-sol
CODEX_EXECUTOR_1_REASONING_EFFORT=high
CODEX_EXECUTOR_2_MODEL=gpt-6.2-sol
CODEX_EXECUTOR_2_REASONING_EFFORT=high
CODEX_DECIDER_MODEL=gpt-6.3-astra
CODEX_DECIDER_REASONING_EFFORT=high
CODEX_VERIFIER_MODEL=gpt-6.2-sol
CODEX_VERIFIER_REASONING_EFFORT=high
CODEX_REVIEWER_MODEL=gpt-6.3-astra
CODEX_REVIEWER_REASONING_EFFORT=high
```

В `light` для единственного исполнителя используй префикс `CODEX_AGENT_`.
Подробности есть в [справочнике полей](placeholders.md#агенты).

```bash
./init.sh --target /path/to/project --agent codex --profile product --values my.values
```

## Начало работы

Открой целевой проект в новой сессии. Поставь задачу или попроси продолжить
пункт `[>]`. В Codex для запуска хуков подтверди доверие проекту и разреши хуки.

Установка сохраняет существующие инструкции и планы. Если в проекте уже есть
`AGENTS.md` или `CLAUDE.md`, перенеси в них нужные правила HARNESS вручную.

[Установка и команды](HARNESS.md) · [Настройка проекта](CUSTOMIZE.md)
