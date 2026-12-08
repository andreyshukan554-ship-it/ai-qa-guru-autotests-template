# Cursor (Grok Build)

Cursor переименован в Grok Build: ссылки `cursor.com/docs` ведут на `docs.grok.com/build`. Пути в проекте прежние: `.cursor/...` [1].

**Подхватывается само:**
- `AGENTS.md` в корне и в подпапках [1]. Когда грузятся вложенные - в документации не сказано (не проверено);
- скиллы из `.agents/skills` (а также `.cursor/skills`, `.claude/skills`, `.codex/skills`) [2].

**Руками:** ничего. Свои правила по путям Cursor держит в `.cursor/rules/*.mdc` (только `.mdc`, обычный `.md` там игнорируется) [1]. В шаблоне вместо них вложенные `AGENTS.md`, чтобы правила были общими для всех агентов.

**Проверить:** в чате агента спросить "какие правила и скиллы ты видишь в этом проекте?".

**Хуки:** есть, `.cursor/hooks.json`, свои имена событий (`beforeShellExecution`, `afterFileEdit`), блокировка кодом выхода 2 [3]. Документация говорит, что Cursor умеет загружать хуки Claude Code, но страница с подробностями недоступна - не проверено.

**Типовые проблемы:** читает CLAUDE.md или нет - не проверено; в шаблоне это неважно, все правила в `AGENTS.md`.

1. https://docs.grok.com/build/agents-window/rules
2. https://docs.grok.com/build/agents-window/skills
3. https://docs.grok.com/build/agents-window/hooks
