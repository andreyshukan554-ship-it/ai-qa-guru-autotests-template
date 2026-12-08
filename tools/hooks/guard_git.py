"""Хук PreToolUse для Bash: блокирует git commit и git push без явного разрешения человека.

Claude Code передает на stdin JSON с полем tool_input.command. Код выхода 2 блокирует вызов,
текст из stderr видит агент (https://code.claude.com/docs/en/hooks).
Разрешение дает только человек: запустить агент с ALLOW_GIT_WRITE=1 в окружении.
Строка в самой команде (ALLOW_GIT_WRITE=1 git push) не помогает: хук смотрит свое окружение.
"""
import json
import os
import re
import sys

# git, возможно с опциями (-C path, -c key=value), затем commit или push
GIT_WRITE = re.compile(r"(?:^|[;&|(`\s])git(?:\s+-[Cc]\s+\S+|\s+--?[\w-]+(?:=\S+)?)*\s+(commit|push)(?![\w-])")


def main() -> int:
    try:
        command = json.load(sys.stdin).get("tool_input", {}).get("command", "")
    except (json.JSONDecodeError, AttributeError):
        return 0  # не наш формат - не мешаем
    match = GIT_WRITE.search(command)
    if not match or os.environ.get("ALLOW_GIT_WRITE") == "1":
        return 0
    print(f"BLOCKED: git {match.group(1)} запрещен правилами проекта (AGENTS.md, раздел Границы). "
          "Сообщи человеку, что изменения готовы, и предложи команду - он выполнит ее сам. "
          "Хук: tools/hooks/guard_git.py", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
