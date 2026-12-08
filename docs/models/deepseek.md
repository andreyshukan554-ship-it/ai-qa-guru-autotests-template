# DeepSeek

DeepSeek дает Anthropic-совместимый API, поэтому Claude Code работает с ним без прокси [1].

**Нужно:** ключ на https://platform.deepseek.com/ и баланс. Ключ - в `.env`: `DEEPSEEK_API_KEY=...`.

**Запуск:** `scripts/run/claude-deepseek.sh`. Скрипт выставляет переменные из официальной инструкции DeepSeek [1]:

| Переменная | Значение |
|---|---|
| `ANTHROPIC_BASE_URL` | `https://api.deepseek.com/anthropic` |
| `ANTHROPIC_AUTH_TOKEN` | ключ из `DEEPSEEK_API_KEY` |
| `ANTHROPIC_MODEL`, `ANTHROPIC_DEFAULT_OPUS_MODEL`, `ANTHROPIC_DEFAULT_SONNET_MODEL` | `deepseek-flash[1m]` |
| `ANTHROPIC_DEFAULT_HAIKU_MODEL`, `CLAUDE_CODE_SUBAGENT_MODEL` | `deepseek-flash` |

Модели меняются часто: на 5 декабря 2026 это `deepseek-flash` и `deepseek-v4-pro` [1]. Другие имена - через `DEEPSEEK_MODEL` и `DEEPSEEK_FAST_MODEL` в `.env`. Старая переменная `ANTHROPIC_SMALL_FAST_MODEL` в Claude Code устарела [2].

**Слабый ноутбук:** подходит, все считается в облаке. Дешевле Claude.

**Что учесть:** модель слабее в работе с инструментами, скиллы подхватывает реже. Anthropic такую связку официально не поддерживает [3].

**Проверено:** не проверено на практике - профиль собран по документации [1], живой запрос без ключа сделать не удалось.

1. https://api-docs.deepseek.com/quick_start/agent_integrations/claude_code
2. https://code.claude.com/docs/en/env-vars
3. https://code.claude.com/docs/en/llm-gateway
