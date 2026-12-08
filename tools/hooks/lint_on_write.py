"""Хук PostToolUse для Edit|Write: после записи файла в tests/ прогоняет tools/lint_tests.py.

Claude Code передает на stdin JSON с полем tool_input.file_path. Для PostToolUse код выхода 2
не отменяет запись, а показывает агенту stderr - он видит нарушения и исправляет их
(https://code.claude.com/docs/en/hooks).
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    try:
        path = json.load(sys.stdin).get("tool_input", {}).get("file_path", "")
    except (json.JSONDecodeError, AttributeError):
        return 0
    file = Path(path).resolve() if path else None
    if not file or file.suffix != ".py" or not file.exists():
        return 0
    try:
        rel = file.relative_to(ROOT)
    except ValueError:
        return 0
    if rel.parts[0] != "tests" or "_bad_examples" in rel.parts or not rel.name.startswith("test_"):
        return 0
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "lint_tests.py"), str(file)],
                            capture_output=True, text=True, cwd=ROOT)
    if result.returncode == 0:
        return 0
    print(f"Линтер тестов нашел нарушения в {rel} (правила - tests/AGENTS.md). Исправь их:\n"
          f"{result.stdout}{result.stderr}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
