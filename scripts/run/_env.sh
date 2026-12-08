# Общая часть профилей: читает .env из корня проекта (только строки KEY=VALUE, без выполнения кода).
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
if [ -f "$ROOT/.env" ]; then
  while IFS='=' read -r key value; do
    case "$key" in ''|\#*) continue ;; esac
    value="${value%\"}"; value="${value#\"}"
    # переменная из окружения важнее .env
    if [ -z "$(printenv "$key")" ]; then export "$key=$value"; fi
  done < "$ROOT/.env"
fi
command -v claude >/dev/null || { echo "claude не найден: https://code.claude.com/docs/en/setup"; exit 1; }
