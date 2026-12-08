# Qwen Code

**Поставить:** https://qwenlm.github.io/qwen-code-docs/. Модель подключается настройками Qwen Code, см. `docs/models/README.md`.

**Подхватывается само:**
- `QWEN.md`, а если в репозитории есть `AGENTS.md` - и он [1];
- инструкции ищутся от текущей папки вверх до корня репозитория. Читает ли Qwen Code вложенные файлы в подпапках - не проверено [2];
- скиллы из `.agents/skills` и `.qwen/skills`, без настройки [3].

**Руками:** ничего. Личные скиллы - `~/.qwen/skills` или `~/.agents/skills` [3]. Дополнительные папки скиллов - настройка `skills.directories` [3].

**Проверить:** спросить "какие скиллы тебе доступны?".

**Хуки:** есть, ключ `hooks` в `.qwen/settings.json`, события `PreToolUse` и `PostToolUse`, блокировка кодом выхода 2. Имена инструментов свои: `run_shell_command`, `write_file` [4]. В шаблоне не настроены.

**Типовые проблемы:** если в `.qwen/skills` и `.agents/skills` есть скиллы с одним именем, побеждает `.qwen` [3].

1. https://qwenlm.github.io/qwen-code-docs/en/users/features/memory/
2. https://qwenlm.github.io/qwen-code-docs/en/users/configuration/settings/
3. https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/
4. https://qwenlm.github.io/qwen-code-docs/en/users/features/hooks/
