"""Список падений из JUnit XML или папки allure-results.

Запуск: python failures.py reports/junit.xml | allure-results [--json]
Коды выхода: 0 - падений нет, 1 - есть падения, 2 - не удалось прочитать вход.
"""
import ast
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def requirement_of(classname: str, name: str) -> list[str]:
    """BR из маркера req: читаем исходник теста по classname из JUnit."""
    path = Path(*classname.split(".")).with_suffix(".py")
    if not path.exists():
        return []
    base = name.split("[", 1)[0]
    for node in ast.walk(ast.parse(path.read_text("utf-8"))):
        if isinstance(node, ast.FunctionDef) and node.name == base:
            for deco in node.decorator_list:
                if isinstance(deco, ast.Call) and ast.unparse(deco.func).endswith("mark.req"):
                    return [a.value for a in deco.args if isinstance(a, ast.Constant)]
    return []


def from_junit(path: Path) -> list[dict]:
    result = []
    for case in ET.parse(path).getroot().iter("testcase"):
        for kind in ("failure", "error"):
            node = case.find(kind)
            if node is not None:
                classname, name = case.get("classname", ""), case.get("name", "")
                result.append({"test": f"{classname}::{name}", "kind": kind,
                               "req": requirement_of(classname, name),
                               "message": (node.get("message") or "").strip()[:500]})
    return result


def from_allure(folder: Path) -> list[dict]:
    result = []
    for file in sorted(folder.glob("*-result.json")):
        data = json.loads(file.read_text("utf-8"))
        if data.get("status") in ("failed", "broken"):
            tags = [l["value"] for l in data.get("labels", []) if l.get("name") == "tag"]
            result.append({"test": data.get("fullName") or data.get("name"), "kind": data["status"],
                           "req": [t for t in tags if t.startswith("BR-")],
                           "title": data.get("name"),
                           "message": (data.get("statusDetails", {}).get("message") or "").strip()[:500]})
    return result


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--json"]
    if len(args) != 1:
        print(__doc__)
        return 2
    source = Path(args[0])
    try:
        failures = from_allure(source) if source.is_dir() else from_junit(source)
    except (OSError, ET.ParseError, json.JSONDecodeError) as exc:
        print(f"Не удалось прочитать {source}: {exc}", file=sys.stderr)
        return 2
    if "--json" in sys.argv:
        print(json.dumps(failures, ensure_ascii=False, indent=2))
    else:
        for item in failures:
            print(f"[{item['kind']}] {item['test']}  {', '.join(item['req']) or 'нет BR'}")
            print(f"    {item['message'].splitlines()[0] if item['message'] else '(без сообщения)'}")
        print(f"Падений: {len(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
