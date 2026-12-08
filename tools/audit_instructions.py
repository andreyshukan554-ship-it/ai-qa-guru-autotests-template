"""Инвентаризация текстов, которые видит агент: сколько их и во что они обходятся.

Что ищем:
  - AGENTS.md на всех уровнях и CLAUDE.md;
  - скиллы .agents/skills/** (описание из frontmatter, тело SKILL.md, references/);
  - specs/**/*.md;
  - docs/**/*.md, на которые ссылается хоть один AGENTS.md.

Тип файла:
  всегда       - попадает в контекст каждой сессии (корневые правила, описания скиллов);
  по требованию - агент подгружает при работе с папкой, при вызове скилла или по ссылке;
  документация - для людей, агент читает только если сам решит.

Токены - грубая оценка без внешних API: байты UTF-8 / 4. Для русского текста это
ближе к реальности, чем символы / 4, но точное число дает только токенизатор модели.

Запуск: python tools/audit_instructions.py [--json | --md]
Коды выхода: 0 - отчет построен, 2 - ошибка.
"""
import argparse
import json
import math
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALWAYS, ON_DEMAND, DOCS = "всегда", "по требованию", "документация"
SKIP_DIRS = {".git", ".venv", "node_modules", "__pycache__", "examples", "_bad_examples"}


@dataclass
class Item:
    path: str
    kind: str
    bytes: int
    tokens: int
    note: str


def tokens(text_or_bytes: int | str) -> int:
    size = text_or_bytes if isinstance(text_or_bytes, int) else len(text_or_bytes.encode("utf-8"))
    return math.ceil(size / 4)


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def walk(pattern: str) -> list[Path]:
    return sorted(p for p in ROOT.glob(pattern)
                  if p.is_file() and not SKIP_DIRS & set(p.relative_to(ROOT).parts))


def frontmatter_description(text: str) -> str:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return match.group(1) if match else ""


def referenced_docs(agents_files: list[Path]) -> set[Path]:
    """docs/*.md, упомянутые в AGENTS.md: путь к файлу или к папке целиком."""
    found: set[Path] = set()
    for file in agents_files:
        for ref in re.findall(r"docs/[\w./-]*", file.read_text("utf-8")):
            target = ROOT / ref.rstrip(".,")
            if target.is_file() and target.suffix == ".md":
                found.add(target)
            elif target.is_dir():
                found.update(p for p in target.rglob("*.md"))
    return found


def inventory() -> list[Item]:
    items: list[Item] = []
    agents = walk("**/AGENTS.md")
    for path in agents + walk("**/CLAUDE.md"):
        root_level = path.parent == ROOT
        size = path.stat().st_size
        items.append(Item(rel(path), ALWAYS if root_level else ON_DEMAND, size, tokens(size),
                          "корневые правила" if root_level else "вложенные правила папки"))
    for skill in walk(".agents/skills/*/SKILL.md"):
        text = skill.read_text("utf-8")
        head = frontmatter_description(text)
        items.append(Item(rel(skill) + " (frontmatter)", ALWAYS, len(head.encode()),
                          tokens(head), "имя и описание скилла видны в каждой сессии"))
        body = text[len(head):]
        items.append(Item(rel(skill), ON_DEMAND, len(body.encode()), tokens(body),
                          "тело скилла, грузится при вызове"))
        for ref in sorted((skill.parent / "references").glob("*.md")):
            size = ref.stat().st_size
            items.append(Item(rel(ref), ON_DEMAND, size, tokens(size), "по ссылке из скилла"))
        readme = skill.parent / "README.md"
        if readme.exists():
            size = readme.stat().st_size
            items.append(Item(rel(readme), DOCS, size, tokens(size), "для людей"))
    for path in walk("specs/**/*.md"):
        size = path.stat().st_size
        items.append(Item(rel(path), ON_DEMAND, size, tokens(size), "спека"))
    for path in sorted(referenced_docs(agents)):
        size = path.stat().st_size
        items.append(Item(rel(path), DOCS, size, tokens(size), "docs по ссылке из AGENTS.md"))
    return items


def totals(items: list[Item]) -> dict[str, int]:
    result = {ALWAYS: 0, ON_DEMAND: 0, DOCS: 0}
    for item in items:
        result[item.kind] += item.tokens
    skills = sum(i.tokens for i in items if i.path.startswith(".agents/skills")
                 and i.kind == ON_DEMAND)
    return {"always": result[ALWAYS], "on_demand": result[ON_DEMAND], "docs": result[DOCS],
            "skills_on_demand": skills}


def as_table(items: list[Item], sums: dict[str, int], markdown: bool) -> str:
    lines = []
    if markdown:
        lines += ["| Файл | Тип | Байт | ~Токенов | Что это |", "|---|---|---|---|---|"]
        lines += [f"| `{i.path}` | {i.kind} | {i.bytes} | {i.tokens} | {i.note} |" for i in items]
    else:
        width = max(len(i.path) for i in items)
        lines.append(f"{'Файл':{width}}  {'Тип':13}  {'Байт':>6}  {'~Токенов':>8}")
        lines += [f"{i.path:{width}}  {i.kind:13}  {i.bytes:>6}  {i.tokens:>8}" for i in items]
    lines += [
        "",
        f"Всегда в контексте каждой сессии: ~{sums['always']} токенов",
        f"По требованию (вложенные правила, тела скиллов, спеки): ~{sums['on_demand']} токенов, "
        f"из них скиллы ~{sums['skills_on_demand']}",
        f"Документация по ссылкам из AGENTS.md: ~{sums['docs']} токенов",
        "Оценка грубая: байты / 4. Плюс к этому агент получает системный промпт и описания "
        "инструментов своей обвязки - их здесь нет.",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Инвентаризация текстов для агента")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--md", action="store_true", help="таблица markdown для отчета")
    args = parser.parse_args()
    try:
        items = inventory()
    except OSError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2
    sums = totals(items)
    if args.json:
        print(json.dumps({"files": [asdict(i) for i in items], "totals": sums},
                         ensure_ascii=False, indent=2))
    else:
        print(as_table(items, sums, markdown=args.md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
