# Anthropic

Обычный вход в Claude Code: подписка Claude (команда `/login`) или ключ API в `ANTHROPIC_API_KEY` [1].

**Запуск:** `scripts/run/claude-anthropic.sh`. Скрипт убирает переменные других профилей (`ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_MODEL` и др.), чтобы они не перехватили запросы. Модель можно задать в `.env`: `CLAUDE_MODEL=opus`.

**Слабый ноутбук:** подходит, все считается в облаке.

**Что учесть:** это эталон для сравнения. Скиллы и хуки шаблона проверялись на нем.

**Проверено:** на Linux, Claude Code, модели Claude.

1. https://code.claude.com/docs/en/env-vars
