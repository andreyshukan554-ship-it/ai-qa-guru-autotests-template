#!/bin/sh
# Claude Code с моделями DeepSeek через их Anthropic-совместимый API.
# Источник: https://api-docs.deepseek.com/quick_start/agent_integrations/claude_code
. "$(dirname "$0")/_env.sh"
[ -n "$DEEPSEEK_API_KEY" ] || { echo "Нет DEEPSEEK_API_KEY: впиши ключ в .env (см. .env.example)"; exit 1; }
MAIN="${DEEPSEEK_MODEL:-deepseek-flash[1m]}"
FAST="${DEEPSEEK_FAST_MODEL:-deepseek-flash}"
export ANTHROPIC_BASE_URL="https://api.deepseek.com/anthropic"
export ANTHROPIC_AUTH_TOKEN="$DEEPSEEK_API_KEY"
export ANTHROPIC_MODEL="$MAIN"
export ANTHROPIC_DEFAULT_OPUS_MODEL="$MAIN"
export ANTHROPIC_DEFAULT_SONNET_MODEL="$MAIN"
export ANTHROPIC_DEFAULT_HAIKU_MODEL="$FAST"
export CLAUDE_CODE_SUBAGENT_MODEL="$FAST"
unset ANTHROPIC_API_KEY
echo "Профиль: deepseek | адрес: $ANTHROPIC_BASE_URL | модель: $MAIN, быстрая: $FAST"
exec claude "$@"
