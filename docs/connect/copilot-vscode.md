# GitHub Copilot в VS Code

**Поставить:** VS Code и расширение GitHub Copilot. В VS Code сессии чата делятся на "harness": Copilot, Claude, Codex, Local. Часть настроек ниже действует только в Local [2].

**Подхватывается само:**
- `AGENTS.md` в корне (`chat.useAgentsMdFile`, включено по умолчанию) [1][2];
- скиллы из `.agents/skills`, `.claude/skills`, `.github/skills` [3];
- хуки из `.claude/settings.json` - VS Code читает этот файл, функция в статусе preview [4].

**Руками:** вложенные `tests/AGENTS.md` и `tests/ui/AGENTS.md` включаются экспериментальной настройкой `chat.useNestedAgentsMdFiles` (по умолчанию выключена) [2]. Без нее агента ведет ссылка из корневого `AGENTS.md`.

**Проверить:** в чате спросить "какие инструкции и скиллы ты используешь?"; в ответе Copilot есть список References с файлами.

**Типовые проблемы:**
- `CLAUDE.md` Copilot Chat в VS Code не читает (читают Copilot CLI и облачный агент) [5]. Шаблону это не мешает: правила в `AGENTS.md`.
- Как Copilot трактует код выхода 2 у хуков Claude Code - не проверено.

1. https://code.visualstudio.com/docs/copilot/customization/custom-instructions
2. https://code.visualstudio.com/docs/agents/reference/ai-settings
3. https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
4. https://code.visualstudio.com/docs/copilot/customization/hooks
5. https://docs.github.com/en/copilot/reference/custom-instructions-support
