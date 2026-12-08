#!/bin/sh
# Claude Code с моделями Anthropic: обычный вход (подписка или ANTHROPIC_API_KEY).
. "$(dirname "$0")/_env.sh"
unset ANTHROPIC_BASE_URL ANTHROPIC_AUTH_TOKEN ANTHROPIC_MODEL \
  ANTHROPIC_DEFAULT_OPUS_MODEL ANTHROPIC_DEFAULT_SONNET_MODEL ANTHROPIC_DEFAULT_HAIKU_MODEL \
  CLAUDE_CODE_SUBAGENT_MODEL
echo "Профиль: anthropic | адрес: api.anthropic.com | модель: ${CLAUDE_MODEL:-по умолчанию Claude Code}"
if [ -n "$CLAUDE_MODEL" ]; then exec claude --model "$CLAUDE_MODEL" "$@"; fi
exec claude "$@"
