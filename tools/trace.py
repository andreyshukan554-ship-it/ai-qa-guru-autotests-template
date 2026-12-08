"""Покрытие требований: какие правила (BS-x) проверены тестами (по маркерам @pytest.mark.req).

Запуск:
  python tools/trace.py                 таблица правило -> тесты и список непокрытых
  python tools/trace.py --json          то же в JSON
  python tools/trace.py --min 80        код 1, если покрыто меньше 80% правил
  python tools/trace.py tests/api/x.py  только по указанным файлам или папкам
Коды выхода: 0 - отчет построен (и порог выполнен), 1 - порог не выполнен, 2 - ошибка.
"""
import argparse
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def requirements() -> dict[str, str]:
    text = (ROOT / "specs" / "requirements.md").read_text("utf-8")
    return dict(re.findall(r"^### ([A-Z]+-\d+)\. (.+)$", text, re.M))


def test_files(paths: list[str]) -> list[Path]:
    files = []
    for raw in paths or [str(ROOT / "tests")]:
        path = Path(raw)
        found = [path] if path.is_file() else sorted(path.rglob("test_*.py"))
        files.extend(p for p in found if "_bad_examples" not in p.parts)
    return files


def markers(path: Path) -> list[tuple[str, list[str]]]:
    result = []
    for node in ast.walk(ast.parse(path.read_text("utf-8"))):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
            ids = []
            for deco in node.decorator_list:
                if isinstance(deco, ast.Call) and ast.unparse(deco.func).endswith("mark.req"):
                    ids += [a.value for a in deco.args if isinstance(a, ast.Constant)]
            result.append((node.name, ids))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Покрытие требований тестами")
    parser.add_argument("paths", nargs="*")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--min", type=float, default=0, help="минимальный процент покрытых правил")
    args = parser.parse_args()
    try:
        rules = requirements()
        coverage: dict[str, list[str]] = {rule: [] for rule in rules}
        for path in test_files(args.paths):
            rel = path.resolve().relative_to(ROOT) if path.resolve().is_relative_to(ROOT) else path
            for test, ids in markers(path):
                for rule in ids:
                    coverage.setdefault(rule, []).append(f"{rel}::{test}")
    except (OSError, SyntaxError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 2
    uncovered = [r for r in rules if not coverage[r]]
    unknown = sorted(set(coverage) - set(rules))
    percent = round(100 * (len(rules) - len(uncovered)) / len(rules), 1) if rules else 0.0

    if args.json:
        print(json.dumps({"rules": len(rules), "covered_percent": percent, "uncovered": uncovered,
                          "unknown": unknown, "coverage": coverage}, ensure_ascii=False, indent=2))
    else:
        print("| ID | Правило | Тестов | Тесты |\n|---|---|---|---|")
        for rule, title in rules.items():
            tests = coverage[rule]
            names = ", ".join(t.split("::")[1] for t in tests[:3]) + (" ..." if len(tests) > 3 else "")
            print(f"| {rule} | {title} | {len(tests)} | {names or 'НЕ ПОКРЫТО'} |")
        print(f"\nПокрыто правил: {len(rules) - len(uncovered)} из {len(rules)} ({percent}%)")
        if uncovered:
            print("Не покрыты:", ", ".join(uncovered))
        if unknown:
            print("Маркеры на несуществующие правила:", ", ".join(unknown))
    return 1 if percent < args.min else 0


if __name__ == "__main__":
    sys.exit(main())
