"""Проверка скиллов по стандарту Agent Skills (https://agentskills.io/specification) и правилам шаблона.

name: 1-64 символа, a-z, 0-9, дефис, без -- и дефиса по краям, совпадает с именем папки.
description: 1-1024 символа, в шаблоне обязательно есть "НЕ используй для".
SKILL.md: не длиннее 150 строк, есть раздел "Готово, когда", ссылки на файлы скилла существуют.
Коды выхода: 0 - все в порядке, 1 - есть проблемы.
"""
import re
import sys
from pathlib import Path

import json

ROOT = Path(__file__).resolve().parent.parent
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def parse_frontmatter(text: str) -> dict:
    """Простые поля frontmatter "ключ: значение" (значение в кавычках - как JSON-строка)."""
    meta = {}
    for line in text.splitlines():
        key, sep, value = line.partition(":")
        if not sep or line.startswith(" "):
            continue
        value = value.strip()
        meta[key.strip()] = json.loads(value) if value.startswith('"') else value
    return meta


def check(skill_dir: Path) -> list[str]:
    problems = []
    skill = skill_dir / "SKILL.md"
    if not skill.exists():
        return [f"{skill_dir.name}: нет SKILL.md"]
    text = skill.read_text("utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return [f"{skill_dir.name}: нет frontmatter"]
    meta = parse_frontmatter(match.group(1))
    name, desc = str(meta.get("name", "")), str(meta.get("description", ""))
    if not NAME.match(name) or len(name) > 64:
        problems.append(f"{skill_dir.name}: name '{name}' не по стандарту")
    if name != skill_dir.name:
        problems.append(f"{skill_dir.name}: name '{name}' не совпадает с папкой")
    if not 1 <= len(desc) <= 1024:
        problems.append(f"{skill_dir.name}: description {len(desc)} символов, нужно 1-1024")
    if "НЕ используй для" not in desc:
        problems.append(f"{skill_dir.name}: в description нет 'НЕ используй для'")
    lines = text.count("\n") + 1
    if lines > 150:
        problems.append(f"{skill_dir.name}: SKILL.md {lines} строк, лимит шаблона 150")
    if "## Готово, когда" not in text:
        problems.append(f"{skill_dir.name}: нет раздела 'Готово, когда'")
    for link in re.findall(r"\]\(((?:references|scripts|examples)/[^)]+)\)", text):
        if not (skill_dir / link).exists():
            problems.append(f"{skill_dir.name}: ссылка на несуществующий файл {link}")
    return problems


def main() -> int:
    dirs = sorted(p for p in (ROOT / ".agents" / "skills").iterdir() if p.is_dir())
    problems = [p for d in dirs for p in check(d)]
    linked = ROOT / ".claude" / "skills"
    if not (linked.exists() and {p.name for p in linked.iterdir() if p.is_dir()} >= {d.name for d in dirs}):
        problems.append(".claude/skills не видит скиллы из .agents/skills: sh tools/link-skills.sh")
    for line in problems:
        print(f"- {line}")
    print(f"Скиллов: {len(dirs)}, проблем: {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
