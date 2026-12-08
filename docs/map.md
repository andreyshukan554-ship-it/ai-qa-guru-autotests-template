# Карта механизмов

Что в этом репозитории управляет агентом, когда это попадает к нему в контекст и насколько можно на это рассчитывать.

| Механизм | Где | Когда агент это видит | Гарантия |
|---|---|---|---|
| Корневые правила | `AGENTS.md` (+ `CLAUDE.md` = `@AGENTS.md`) | всегда, в начале сессии | просьба: модель может не выполнить |
| Вложенные правила | `tests/AGENTS.md`, `tests/ui/AGENTS.md` | при работе с файлами в папке, если агент это умеет (см. `compatibility.md`); иначе по ссылке из корня | просьба |
| Конституция | `specs/constitution.md` | когда агент открывает specs или по ссылке из `AGENTS.md` | просьба |
| Скиллы | `.agents/skills/*/SKILL.md` | в начале видны только `name` и `description`; полный текст - когда задача совпала с описанием или скилл позвали явно | просьба, но с готовой процедурой |
| Скрипты скиллов | `.agents/skills/*/scripts/` | когда скилл велит их запустить | детерминированно, если запущены |
| Проверки | `make check`: скиллы, тест-дизайн, линтер, покрытие требований, тесты; `make contract` - отдельно | когда их запускает агент, человек или CI | детерминированно |
| Хуки | `.claude/settings.json` -> `tools/hooks/` | на каждом вызове инструмента, без участия модели | **гарантия**: код, а не просьба |

## Почему хуки отдельно

Все остальное - текст, который модель читает и может не выполнить: забыть, перепутать, решить, что "сейчас можно". Хук - это программа, которую запускает сам агент-обвязка до или после вызова инструмента. Модель не может его пропустить: `git push` блокируется кодом выхода 2 раньше, чем команда выполнится.

В шаблоне два хука:
- `PreToolUse` на `Bash` - `tools/hooks/guard_git.py` блокирует `git commit` и `git push`. Разрешить может только человек: запустить агент с `ALLOW_GIT_WRITE=1`.
- `PostToolUse` на `Edit|Write` - `tools/hooks/lint_on_write.py` прогоняет линтер по записанному тесту и возвращает нарушения агенту.

Последний рубеж - CI (`.github/workflows/tests.yml`): те же проверки на каждый push, независимо от того, каким агентом или руками написан код.

Формат хуков Claude Code: https://code.claude.com/docs/en/hooks

## Хуки у других агентов

| Агент | Хуки | Чем отличаются | Источник |
|---|---|---|---|
| Codex | есть | `.codex/hooks.json`, события `PreToolUse` / `PostToolUse`, блок кодом 2 - близко к Claude Code | https://learn.chatgpt.com/docs/hooks |
| Cursor (Grok Build) | есть | `.cursor/hooks.json`, свои события (`beforeShellExecution`, `afterFileEdit`), блок кодом 2; заявлена загрузка хуков Claude Code, детали не проверены | https://docs.grok.com/build/agents-window/hooks |
| Antigravity | есть | `.agents/hooks.json`, свой формат входа (camelCase), блок через `"decision": "deny"` в выводе | https://antigravity.google/docs/hooks.md |
| Copilot в VS Code | preview | `.github/hooks/*.json`, читает и `.claude/settings.json`; как трактует код 2 - не проверено | https://code.visualstudio.com/docs/copilot/customization/hooks |
| OpenCode | нет, есть плагины | код на TypeScript в `.opencode/plugins/` | https://opencode.ai/docs/plugins/ |
| Qwen Code | есть | `hooks` в `.qwen/settings.json`, свои имена инструментов (`run_shell_command`) | https://qwenlm.github.io/qwen-code-docs/en/users/features/hooks/ |

Вывод для проекта: скрипты проверок пишутся один раз (`tools/hooks/`, `tools/lint_tests.py`), а подключение к каждому агенту - тонкий адаптер в его формате. И последний рубеж, который не зависит от агента, - `make check` в CI.
