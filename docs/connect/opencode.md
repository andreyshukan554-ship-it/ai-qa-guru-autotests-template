# OpenCode

**Поставить:** https://opencode.ai/docs/. Модель подключается настройками OpenCode, см. `docs/models/README.md`.

**Подхватывается само:**
- `AGENTS.md`; если в папке его нет, OpenCode читает `CLAUDE.md` [1];
- вложенные `AGENTS.md` - когда агент читает файл в этой папке [1];
- скиллы из `.agents/skills` (а также `.opencode/skills`, `.claude/skills`) [2].

**Руками:** ничего. Личные скиллы - `~/.config/opencode/skills`, `~/.claude/skills` или `~/.agents/skills` [2].

**Проверить:** спросить "какие скиллы тебе доступны?".

**Хуки:** отдельного механизма хуков нет, то же делается плагинами в `.opencode/plugins/` [3]. В шаблоне плагинов нет.

**Типовые проблемы:** документация OpenCode разделена на версии V1 и V2, имена ключей в них отличаются (`provider` и `providers`). Смотри версию, которая у тебя установлена.

1. https://opencode.ai/docs/rules/
2. https://opencode.ai/docs/skills/
3. https://opencode.ai/docs/plugins/
