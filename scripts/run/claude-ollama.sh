#!/bin/sh
# Claude Code с моделью через Ollama (нужна Ollama 0.14+).
# Локальная модель: OLLAMA_MODEL=qwen3.5. Облачная: OLLAMA_MODEL=gemma4:cloud (нужен вход в Ollama).
# Источник: https://docs.ollama.com/integrations/claude-code
. "$(dirname "$0")/_env.sh"
URL="${OLLAMA_URL:-http://localhost:11434}"
MODEL="${OLLAMA_MODEL:-qwen3.5}"
curl -sf "$URL/api/version" >/dev/null || { echo "Ollama не отвечает на $URL: запусти Ollama"; exit 1; }
export ANTHROPIC_BASE_URL="$URL"
export ANTHROPIC_AUTH_TOKEN="ollama"
export ANTHROPIC_API_KEY=""
export ANTHROPIC_MODEL="$MODEL"
export ANTHROPIC_DEFAULT_OPUS_MODEL="$MODEL"
export ANTHROPIC_DEFAULT_SONNET_MODEL="$MODEL"
export ANTHROPIC_DEFAULT_HAIKU_MODEL="$MODEL"
export CLAUDE_CODE_SUBAGENT_MODEL="$MODEL"
echo "Профиль: ollama | адрес: $URL | модель: $MODEL"
exec claude --model "$MODEL" "$@"
