"""Проверка слоя решений docs/adr/: формат ADR, поле "Чем проверяется", ссылки и индекс.

У каждого ADR (кроме шаблона 0000-template.md):
  - есть обязательные разделы и статус "<Предложено|Принято|Заменено>, ГГГГ-ММ-ДД";
  - "Чем проверяется" не пустое: цель make есть в Makefile, код T0xx есть в RULES линтера,
    хук tools/hooks/... подключен в .claude/settings.json; если ничего из этого нет - слово "вручную";
  - у статуса "Заменено" есть строка "Заменен: [NNNN](файл.md)" со ссылкой на существующий ADR;
  - ADR есть в индексе docs/adr/README.md, и статус в индексе совпадает с файлом.

Запуск:  python tools/check_adr.py [папка]   по умолчанию docs/adr
Коды выхода: 0 - все в порядке, 1 - есть проблемы.
"""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECTIONS = ["Статус", "Контекст", "Решение", "Отвергли", "Последствия", "Чем проверяется"]
STATUSES = {"Предложено", "Принято", "Заменено"}
ADR_FILE = re.compile(r"^\d{4}-[a-z0-9-]+\.md$")
TEMPLATE = "0000-template.md"


def make_targets() -> set[str]:
    text = (ROOT / "Makefile").read_text("utf-8")
    return set(re.findall(r"^([a-z][a-z0-9-]*):", text, re.M))


def lint_rules() -> set[str]:
    """Коды правил из словаря RULES в tools/lint_tests.py (без импорта модуля)."""
    tree = ast.parse((ROOT / "tools" / "lint_tests.py").read_text("utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "RULES":
            return set(ast.literal_eval(node.value))
    return set()


def sections(text: str) -> dict[str, str]:
    """Разделы "## Название" -> текст раздела."""
    parts = re.split(r"^## +(.+?) *$", text, flags=re.M)
    return {parts[i].strip(): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def status_of(body: str) -> tuple[str, bool]:
    """Первая строка раздела "Статус": значение и есть ли дата."""
    first = body.splitlines()[0].strip() if body else ""
    value = first.split(",")[0].strip()
    return value, bool(re.search(r"\b\d{4}-\d{2}-\d{2}\b", first))


def check_verification(name: str, body: str, targets: set[str], rules: set[str], hooks: str) -> list[str]:
    if not body:
        return [f"{name}: раздел 'Чем проверяется' пустой"]
    problems = []
    makes = re.findall(r"\bmake +([a-z][a-z0-9-]*)", body)
    codes = re.findall(r"\bT\d{3}\b", body)
    scripts = re.findall(r"tools/hooks/[\w.-]+", body)
    for target in makes:
        if target not in targets:
            problems.append(f"{name}: 'Чем проверяется' ссылается на make {target}, такой цели нет в Makefile")
    for code in codes:
        if code not in rules:
            problems.append(f"{name}: 'Чем проверяется' ссылается на {code}, такого правила нет в tools/lint_tests.py")
    for script in scripts:
        if script not in hooks or not (ROOT / script).exists():
            problems.append(f"{name}: хук {script} не подключен в .claude/settings.json или файла нет")
    if not (makes or codes or scripts) and "вручную" not in body.lower():
        problems.append(f"{name}: в 'Чем проверяется' нет ни цели make, ни кода правила, ни хука - "
                        "тогда напиши 'вручную, на ревью'")
    return problems


def check_adr(path: Path, names: set[str], targets: set[str], rules: set[str], hooks: str) -> tuple[list[str], str]:
    name = path.name
    text = path.read_text("utf-8")
    parts = sections(text)
    problems = [f"{name}: нет раздела '{s}'" for s in SECTIONS if s not in parts]
    if not re.match(rf"# ADR-{name[:4]}: \S", text):
        problems.append(f"{name}: первая строка должна быть '# ADR-{name[:4]}: Название'")
    status, has_date = status_of(parts.get("Статус", ""))
    if "Статус" in parts:
        if status not in STATUSES:
            problems.append(f"{name}: статус '{status}', допустимы: {', '.join(sorted(STATUSES))}")
        elif not has_date:
            problems.append(f"{name}: в статусе нет даты ГГГГ-ММ-ДД")
    if "Чем проверяется" in parts:
        problems += check_verification(name, parts["Чем проверяется"], targets, rules, hooks)
    links = parts.get("Заменяет / Заменен", "")
    for target in re.findall(r"\]\(([^)]+\.md)\)", links):
        if target not in names:
            problems.append(f"{name}: ссылка на несуществующий ADR {target}")
    if status == "Заменено":
        replaced = re.search(r"Заменен: *\[[^\]]*\]\(([^)]+\.md)\)", links)
        if not replaced:
            problems.append(f"{name}: статус 'Заменено', но нет строки 'Заменен: [NNNN](файл.md)'")
        elif replaced.group(1) == name:
            problems.append(f"{name}: ADR не может быть заменен самим собой")
    return problems, status


def check_index(adr_dir: Path, statuses: dict[str, str]) -> list[str]:
    readme = adr_dir / "README.md"
    if not readme.exists():
        return ["README.md: нет файла с индексом ADR"]
    index = {}
    for line in readme.read_text("utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        link = re.search(r"\]\((\d{4}-[a-z0-9-]+\.md)\)", cells[0]) if len(cells) >= 4 else None
        if link:
            index[link.group(1)] = cells[2]
    problems = []
    for name, status in statuses.items():
        if name not in index:
            problems.append(f"README.md: {name} нет в индексе")
        elif index[name] != status:
            problems.append(f"README.md: у {name} в индексе статус '{index[name]}', в файле '{status}'")
    for name in index:
        if name not in statuses:
            problems.append(f"README.md: в индексе есть {name}, а файла нет")
    return problems


def main() -> int:
    adr_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "docs" / "adr"
    if not adr_dir.is_dir():
        print(f"- нет папки {adr_dir}")
        return 1
    files = sorted(p for p in adr_dir.glob("*.md") if ADR_FILE.match(p.name) and p.name != TEMPLATE)
    names = {p.name for p in files}
    hooks_file = ROOT / ".claude" / "settings.json"
    hooks = hooks_file.read_text("utf-8") if hooks_file.exists() else ""
    targets, rules = make_targets(), lint_rules()
    problems, statuses = [], {}
    numbers = [p.name[:4] for p in files]
    for number in sorted({n for n in numbers if numbers.count(n) > 1}):
        problems.append(f"номер {number} занят несколькими ADR")
    for path in files:
        found, statuses[path.name] = check_adr(path, names, targets, rules, hooks)
        problems += found
    problems += check_index(adr_dir, statuses)
    for line in problems:
        print(f"- {line}")
    print(f"ADR: {len(files)}, проблем: {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
