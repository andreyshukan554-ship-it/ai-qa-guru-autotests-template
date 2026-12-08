# Совместимость: какой агент что читает

Проверено по официальной документации 5 декабря 2026. Инструменты меняются быстро: перед занятием сверься со ссылками. "не проверено" - в официальной документации ответа не нашлось.

## Матрица

| Агент | Файл инструкций | Вложенные AGENTS.md | Проектные скиллы | Личные скиллы | Хуки | Что сделать в шаблоне |
|---|---|---|---|---|---|---|
| Claude Code | `CLAUDE.md`; `AGENTS.md` с v2.1.277, только если нет `CLAUDE.md` [1] | да, при чтении файла в папке [1] | только `.claude/skills/` [2] | `~/.claude/skills/` [2] | да: `.claude/settings.json` [3] | ничего: `CLAUDE.md` = `@AGENTS.md`, симлинк `.claude/skills` |
| Codex | `AGENTS.md`, `AGENTS.override.md` [4] | только от корня репозитория до папки запуска, при старте [4] | `.agents/skills` в папке запуска, выше и в корне репозитория [5] | `~/.agents/skills` [5] | да: `.codex/hooks.json` [6] | ничего |
| Cursor (теперь Grok Build) | `AGENTS.md` в корне и подпапках [7] | да; когда грузятся - не проверено [7] | `.agents/skills`, `.cursor/skills`, `.claude/skills`, `.codex/skills` [8] | `~/.agents/skills` и др. [8] | да: `.cursor/hooks.json` [9] | ничего |
| Antigravity | `AGENTS.md` или `GEMINI.md` от папки проекта до корня репозитория [10] | **нет**: подпапки ниже рабочей папки не читаются [10] | `.agents/skills/` [11] | `~/.gemini/config/skills/` [11] | да: `.agents/hooks.json`, свой формат [12] | ничего; вложенные правила агент читает по ссылке из корневого `AGENTS.md` |
| Copilot в VS Code | `AGENTS.md`, `.github/copilot-instructions.md` [13] | экспериментально, выключено: `chat.useNestedAgentsMdFiles` [14] | `.github/skills`, `.claude/skills`, `.agents/skills` [15] | `~/.copilot/skills`, `~/.agents/skills` [15] | preview: `.github/hooks/*.json`, читает и `.claude/settings.json` [16] | включить `chat.useNestedAgentsMdFiles` (необязательно) |
| OpenCode | `AGENTS.md`, без него `CLAUDE.md` [17] | да, при чтении файла в папке [17] | `.opencode/skills`, `.claude/skills`, `.agents/skills` [18] | `~/.config/opencode/skills`, `~/.claude/skills`, `~/.agents/skills` [18] | хуков нет, есть плагины [19] | ничего |
| Qwen Code | `QWEN.md`, читает и `AGENTS.md` [20] | вверх до корня репозитория; подпапки - не проверено [21] | `.qwen/skills`, `.agents/skills` без настройки [22] | `~/.qwen/skills`, `~/.agents/skills` [22] | да: `hooks` в `.qwen/settings.json` [23] | ничего |

## Что из этого следует

- **`.agents/skills` читают все, кроме Claude Code.** Поэтому скиллы лежат там, а для Claude Code есть симлинк `.claude/skills -> ../.agents/skills`.
- **Вложенные AGENTS.md работают не везде.** Antigravity их не читает, Codex читает только по пути от корня до папки запуска, у Copilot они выключены по умолчанию. Поэтому корневой `AGENTS.md` прямо говорит: "перед работой с тестами прочитай `tests/AGENTS.md`". Ссылка работает в любом агенте, а автозагрузка - бонус.
- **Хуки у всех свои.** Формат Claude Code (`.claude/settings.json`) понимают Claude Code и, по документации, Copilot в VS Code и Cursor. Для остальных хук пришлось бы описать заново в их формате. Сами скрипты в `tools/hooks/` общие.
- **Claude Code и AGENTS.md.** По документации [1] `CLAUDE.local.md` тоже считается файлом `CLAUDE.md`: если он есть, `AGENTS.md` напрямую не читается. Импорт `@AGENTS.md` из `CLAUDE.md` работает всегда, поэтому шаблон на него и опирается.
- **Cursor переименован в Grok Build.** Ссылки `cursor.com/docs` ведут на `docs.grok.com/build`, пути в проекте остались `.cursor/...` [7].

## Источники

1. Claude Code, память и AGENTS.md: https://code.claude.com/docs/en/memory
2. Claude Code, скиллы: https://code.claude.com/docs/en/skills
3. Claude Code, хуки: https://code.claude.com/docs/en/hooks
4. Codex, AGENTS.md: https://learn.chatgpt.com/docs/agent-configuration/agents-md (редирект с developers.openai.com/codex/guides/agents-md)
5. Codex, скиллы: https://learn.chatgpt.com/docs/build-skills
6. Codex, хуки: https://learn.chatgpt.com/docs/hooks
7. Cursor (Grok Build), правила: https://docs.grok.com/build/agents-window/rules
8. Cursor (Grok Build), скиллы: https://docs.grok.com/build/agents-window/skills
9. Cursor (Grok Build), хуки: https://docs.grok.com/build/agents-window/hooks
10. Antigravity, правила: https://antigravity.google/docs/rules.md
11. Antigravity, скиллы: https://antigravity.google/docs/skills.md
12. Antigravity, хуки: https://antigravity.google/docs/hooks.md
13. VS Code, инструкции: https://code.visualstudio.com/docs/copilot/customization/custom-instructions
14. VS Code, настройки: https://code.visualstudio.com/docs/agents/reference/ai-settings
15. GitHub, Agent Skills: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
16. VS Code, хуки: https://code.visualstudio.com/docs/copilot/customization/hooks
17. OpenCode, правила: https://opencode.ai/docs/rules/
18. OpenCode, скиллы: https://opencode.ai/docs/skills/
19. OpenCode, плагины: https://opencode.ai/docs/plugins/
20. Qwen Code, память: https://qwenlm.github.io/qwen-code-docs/en/users/features/memory/
21. Qwen Code, настройки: https://qwenlm.github.io/qwen-code-docs/en/users/configuration/settings/
22. Qwen Code, скиллы: https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/
23. Qwen Code, хуки: https://qwenlm.github.io/qwen-code-docs/en/users/features/hooks/
24. Стандарт Agent Skills: https://agentskills.io/specification
