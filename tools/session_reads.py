"""Что агент реально читал: разбор логов сессий Claude Code. Пока только Claude Code.

Claude Code пишет каждую сессию в JSONL-файл в ~/.claude/projects/<папка проекта>/,
где <папка проекта> - абсолютный путь проекта, в котором символы кроме букв и цифр
заменены на "-" (/data/work/shop -> -data-work-shop):
https://code.claude.com/docs/en/sessions#where-transcripts-are-stored
Формат строк документация называет внутренним: скрипт опирается на то, что видно
в логах Claude Code 2.1.332, и пропускает незнакомые строки.

Что считаем по каждой сессии:
  - автозагрузка - файлы инструкций, которые Claude Code сам положил в контекст
    (CLAUDE.md, импортированный AGENTS.md, вложенные правила);
  - Read - файлы, которые агент открыл инструментом Read;
  - Bash - файлы, упомянутые в командах (cat tests/AGENTS.md и т.п.);
  - Skill - вызванные скиллы.
Сравниваем с инвентаризацией tools/audit_instructions.py: какие тексты ни разу не открывались.

Запуск:
  python tools/session_reads.py                    сессии этого проекта
  python tools/session_reads.py --last 10          только 10 последних сессий
  python tools/session_reads.py --project /путь    другой проект (например, копия из bench)
  python tools/session_reads.py --logs DIR         папка с *.jsonl напрямую
  python tools/session_reads.py --json
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from audit_instructions import inventory  # noqa: E402


def claude_home() -> Path:
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def logs_dir(project: Path) -> Path:
    return claude_home() / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(project.resolve()))


def iter_paths(value) -> list[str]:
    """Все строки-пути из вложения: path, file_path, files[].path."""
    found = []
    if isinstance(value, dict):
        for key, item in value.items():
            if key in ("path", "file_path", "filePath") and isinstance(item, str):
                found.append(item)
            elif isinstance(item, (dict, list)):
                found.extend(iter_paths(item))
    elif isinstance(value, list):
        for item in value:
            found.extend(iter_paths(item))
    return found


def parse_session(path: Path, project: Path, known: list[str]) -> dict:
    reads: dict[str, set[str]] = defaultdict(set)
    skills: Counter = Counter()
    root = str(project.resolve()) + os.sep

    def note(raw: str, how: str) -> None:
        if raw.startswith(root):
            reads[raw[len(root):]].add(how)
        elif not raw.startswith("/") and raw:
            reads[raw.lstrip("./")].add(how)

    for line in path.open(encoding="utf-8", errors="replace"):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("type") == "attachment":
            attachment = entry.get("attachment") or {}
            if attachment.get("type") in ("instructions", "nested_memory", "memory"):
                for raw in iter_paths(attachment):
                    note(raw, "автозагрузка")
            continue
        message = entry.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, list):
            continue
        for block in content:
            if not isinstance(block, dict) or block.get("type") != "tool_use":
                continue
            name, data = block.get("name"), block.get("input") or {}
            if name == "Read" and isinstance(data.get("file_path"), str):
                note(data["file_path"], "Read")
            elif name == "Skill":
                skills[str(data.get("skill") or data.get("command") or "?")] += 1
            elif name == "Bash" and isinstance(data.get("command"), str):
                for rel in known:
                    if rel in data["command"]:
                        reads[rel].add("Bash")
    return {"session": path.stem, "reads": {k: sorted(v) for k, v in reads.items()},
            "skills": dict(skills)}


def main() -> int:
    parser = argparse.ArgumentParser(description="Что агент читал в сессиях Claude Code")
    parser.add_argument("--project", default=str(ROOT))
    parser.add_argument("--logs", help="папка с *.jsonl (по умолчанию - папка проекта в ~/.claude)")
    parser.add_argument("--last", type=int, help="только N последних сессий")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    project = Path(args.project)
    folder = Path(args.logs) if args.logs else logs_dir(project)
    if not folder.is_dir():
        print(f"Логов нет: {folder}\nЗапусти Claude Code в {project} хотя бы раз. "
              "Другие агенты пока не поддерживаются.", file=sys.stderr)
        return 2
    files = sorted(folder.glob("*.jsonl"), key=lambda p: p.stat().st_mtime)
    if args.last:
        files = files[-args.last:]
    items = inventory()
    known = sorted({i.path.split(" (")[0] for i in items}, key=len, reverse=True)
    sessions = [parse_session(f, project, known) for f in files]

    opened: dict[str, Counter] = defaultdict(Counter)
    skills: Counter = Counter()
    for session in sessions:
        for rel, hows in session["reads"].items():
            for how in hows:
                opened[rel][how] += 1
        skills.update(session["skills"])
    # Только тексты, которые есть в анализируемом проекте (в копиях bench часть удалена)
    texts = sorted({i.path.split(" (")[0] for i in items if (project / i.path.split(" (")[0]).exists()})
    never = [t for t in texts if t not in opened]

    if args.json:
        print(json.dumps({"logs": str(folder), "sessions": len(sessions),
                          "opened": {k: dict(v) for k, v in opened.items() if k in texts},
                          "other_files": sorted(k for k in opened if k not in texts),
                          "skills": dict(skills), "never_opened": never},
                         ensure_ascii=False, indent=2))
        return 0
    print(f"Логи: {folder}\nСессий: {len(sessions)}\n")
    print("Тексты для агента, которые попадали в контекст (в скольких сессиях и как):")
    for rel in texts:
        if rel in opened:
            how = ", ".join(f"{k} {v}" for k, v in sorted(opened[rel].items()))
            print(f"  {rel}: {how}")
    print("\nСкиллы, которые вызывались:", ", ".join(f"{k} x{v}" for k, v in skills.items())
          or "ни одного")
    print(f"\nНи разу не открывались ({len(never)} из {len(texts)}):")
    for rel in never:
        print(f"  {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
