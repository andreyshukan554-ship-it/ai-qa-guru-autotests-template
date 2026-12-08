# Личные скиллы: пример allure-ru

Скилл `allure-ru` - стайлгайд русскоязычных Allure-аннотаций. Автор - yugoru, оригинал: https://github.com/yugoru/allure-styleguide-ru, лицензия MIT. Папка `allure-ru/` скопирована без изменений с коммита `0754a43`, поэтому типографика в ней своя, как в оригинале.

## Почему он здесь, а не в .agents/skills

Это пример **личного** уровня. Проектные скиллы (`.agents/skills/`) работают только в этом репозитории и едут вместе с ним к коллегам. Личный скилл кладется в домашнюю папку и работает во всех твоих проектах, но коллеги его не получат.

Стиль Allure - хороший кандидат на личный скилл: он нужен тебе в каждом проекте, а в чужом проекте может быть свой стайлгайд. Уровни подробно - в `docs/levels.md`.

## Куда класть

| Агент | Папка личных скиллов | Источник |
|---|---|---|
| Claude Code | `~/.claude/skills/` | https://code.claude.com/docs/en/skills |
| Codex, Cursor, OpenCode, Qwen Code, Copilot | `~/.agents/skills/` | см. `docs/compatibility.md` |
| Antigravity | `~/.gemini/config/skills/` | https://antigravity.google/docs/skills.md |

## Установка одной командой

macOS и Linux, из корня репозитория:

```bash
for d in ~/.claude/skills ~/.agents/skills ~/.gemini/config/skills; do mkdir -p "$d" && cp -R examples/personal-skills/allure-ru "$d/"; done
```

Windows, PowerShell, из корня репозитория:

```powershell
foreach ($d in "$HOME\.claude\skills", "$HOME\.agents\skills", "$HOME\.gemini\config\skills") { New-Item -ItemType Directory -Force $d | Out-Null; Copy-Item -Recurse -Force examples\personal-skills\allure-ru $d }
```

Проверка: открой любой другой проект и попроси агента "оформи тесты в аллюре". Скилл должен подхватиться без копирования в проект.

Удалить: убрать папку `allure-ru` из тех же трех мест.
