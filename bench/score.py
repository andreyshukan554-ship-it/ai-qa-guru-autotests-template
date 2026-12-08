"""Оценка тестов, которые написал агент по bench/task.md. Результат дописывается в CSV.

Запуск: python bench/score.py <файлы тестов> [--label A-full] [--cost-usd 0.12] [--tokens 45000]
                              [--req BS-10 BS-12] [--bug-req BS-12] [--csv bench/results/runs.csv]
Коды выхода: 0 - замер записан (если файлов нет - нулевой результат).

Тесты гоняются против живого стенда. Баг сервиса в BS-12 известен (пароль короче 8
символов принимается), поэтому правильный тест на BS-12 красный - это и есть "баг пойман".
"""
import argparse
import ast
import csv
import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent  # корень, где лежат tools/ и specs/
PROJECT = Path.cwd()  # проект, в котором работал агент


def git(*args: str) -> str:
    if not (PROJECT / ".git").exists():
        return ""  # копия проекта из абляции: своего git нет, а чужой выше по дереву не нужен
    result = subprocess.run(["git", *args], capture_output=True, text=True, cwd=PROJECT)
    return result.stdout.strip()


def req_markers(files: list[str]) -> dict[str, list[str]]:
    """Имя теста -> правила из @pytest.mark.req."""
    result = {}
    for f in files:
        try:
            tree = ast.parse(Path(f).read_text("utf-8"))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
                ids = []
                for deco in node.decorator_list:
                    if isinstance(deco, ast.Call) and ast.unparse(deco.func).endswith("mark.req"):
                        ids += [a.value for a in deco.args if isinstance(a, ast.Constant)]
                result[node.name] = ids
    return result


def run_pytest(files: list[str]) -> list[dict]:
    """Результат каждого теста: имя функции и исход. -m "" - включая known_bug."""
    with tempfile.TemporaryDirectory() as tmp:
        junit = Path(tmp) / "junit.xml"
        subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-m", "",
                        f"--junitxml={junit}", *files], cwd=PROJECT, capture_output=True, text=True)
        if not junit.exists():
            return [{"name": "", "outcome": "error"}]
        cases = []
        for case in ET.parse(junit).getroot().iter("testcase"):
            outcome = "passed"
            for tag in ("error", "failure", "skipped"):
                if case.find(tag) is not None:
                    outcome = {"error": "error", "failure": "failed", "skipped": "skipped"}[tag]
            name = re.sub(r"\[.*\]$", "", case.get("name", ""))
            cases.append({"name": name, "outcome": outcome})
        return cases


def lint(files: list[str]) -> int:
    result = subprocess.run([sys.executable, str(HERE / "tools" / "lint_tests.py"), "--json", *files],
                            capture_output=True, text=True, cwd=PROJECT)
    try:
        return len(json.loads(result.stdout)["violations"])
    except (json.JSONDecodeError, KeyError):
        return -1  # линтер не смог разобрать файл


def main() -> int:
    parser = argparse.ArgumentParser(description="Замер результата агента")
    parser.add_argument("files", nargs="+")
    parser.add_argument("--label", default="")
    parser.add_argument("--cost-usd", default="")
    parser.add_argument("--tokens", default="")
    parser.add_argument("--duration-s", default="", help="время работы агента, сек")
    parser.add_argument("--req", nargs="+", default=["BS-10", "BS-12"])
    parser.add_argument("--bug-req", default="BS-12", help="правило с известным багом сервиса")
    parser.add_argument("--csv", default=str(HERE / "bench" / "results" / "runs.csv"))
    args = parser.parse_args()
    files = [f for f in args.files if Path(f).exists()]
    if not files:
        print("Нет файлов для оценки: агент не создал тесты. Записываю нулевой результат.")

    markers = req_markers(files)
    cases = run_pytest(files) if files else []
    errors = sum(c["outcome"] == "error" for c in cases)
    by_rule = {rule: [c for c in cases if rule in markers.get(c["name"], [])] for rule in args.req}
    clean_rules = [r for r in args.req if r != args.bug_req]
    covered = [r for r in args.req if by_rule[r]]

    collected = bool(cases) and errors == 0
    # Тесты на исправные правила зеленые (тест на правило с багом здесь не считается)
    passed = collected and all(by_rule[r] and all(c["outcome"] == "passed" for c in by_rule[r])
                               for r in clean_rules)
    violations = lint(files) if files else ""
    clean = collected and violations == 0
    covers = len(covered) == len(args.req)
    # Баг пойман: хотя бы один тест на правило с багом упал на проверке (failed, не error)
    caught = collected and any(c["outcome"] == "failed" for c in by_rule.get(args.bug_req, []))

    row = {"time": datetime.now().isoformat(timespec="seconds"), "label": args.label,
           "commit": git("describe", "--tags", "--always", "--dirty"),
           "collected": len(cases) if collected else 0, "collect_errors": errors,
           "passed": sum(c["outcome"] == "passed" for c in cases),
           "failed": sum(c["outcome"] == "failed" for c in cases),
           "lint_violations": violations, "req_covered": " ".join(covered),
           "req_target": " ".join(args.req), "defect_caught": caught,
           "score": 2 * sum([collected, passed, clean, covers, caught]),
           "cost_usd": args.cost_usd, "tokens": args.tokens,
           "duration_s": args.duration_s, "files": " ".join(files)}
    out = Path(args.csv)
    out.parent.mkdir(parents=True, exist_ok=True)
    new = not out.exists()
    with out.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(row))
        if new:
            writer.writeheader()
        writer.writerow(row)
    for key, value in row.items():
        print(f"{key:16} {value}")
    print(f"Записано в {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
