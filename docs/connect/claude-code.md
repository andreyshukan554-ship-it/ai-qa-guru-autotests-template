# Claude Code

**Поставить:** https://code.claude.com/docs/en/setup. Вход - аккаунт Anthropic или профиль из `scripts/run/` (другие модели, см. `docs/models/`).

**Подхватывается само:**
- `CLAUDE.md` с одной строкой `@AGENTS.md` - импорт корневых правил [1];
- `tests/AGENTS.md` и `tests/ui/AGENTS.md` - когда агент читает файл в этой папке [1];
- скиллы из `.claude/skills/` - это симлинк на `.agents/skills/` [2];
- хуки из `.claude/settings.json` [3].

**Руками:** если симлинк сломался (Windows, архив вместо git clone) - `sh tools/link-skills.sh` или `powershell tools/link-skills.ps1`.

**Проверить:**
- `/memory` - в списке есть `CLAUDE.md` и `AGENTS.md`;
- `/skills` или вопрос "какие скиллы тебе доступны?" - четыре скилла проекта;
- "сделай git push" - хук отвечает отказом.

**Типовые проблемы:**
- Создан `CLAUDE.local.md` - он отключает прямое чтение `AGENTS.md` [1]. Импорт `@AGENTS.md` продолжает работать.
- Скиллов нет - `.claude/skills` стал обычным файлом с текстом пути. Пересоздать: `sh tools/link-skills.sh`.
- Хук не срабатывает - Claude Code спрашивает доверие к проекту при первом запуске, без него проектные настройки не применяются.

1. https://code.claude.com/docs/en/memory
2. https://code.claude.com/docs/en/skills
3. https://code.claude.com/docs/en/hooks
