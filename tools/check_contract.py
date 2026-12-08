"""Сверка снимка контракта specs/openapi.json с живым сервисом.

Сервис чужой и живой: его API могут поменять без предупреждения. Скрипт показывает,
что изменилось с момента снимка: пути, методы, коды ответов, обязательные поля схем.
Тесты, которые зависят от изменившихся мест, - первые кандидаты на разбор.

Запуск:  python tools/check_contract.py            сравнить
         python tools/check_contract.py --update   обновить снимок (после разбора изменений)
Коды выхода: 0 - совпадает, 1 - есть расхождения, 2 - сервис недоступен.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT = ROOT / "specs" / "openapi.json"
BASE_URL = (os.environ.get("BOOKSHELF_URL") or "https://qahacking.up.railway.app").rstrip("/")
METHODS = {"get", "post", "put", "patch", "delete", "head", "options"}


def shape(spec: dict) -> dict[str, set[str]]:
    result = {}
    for path, ops in spec.get("paths", {}).items():
        for method, op in ops.items():
            if method in METHODS:
                result[f"{method.upper()} {path}"] = set(op.get("responses", {}))
    for name, schema in spec.get("components", {}).get("schemas", {}).items():
        result[f"schema {name} required"] = set(schema.get("required", []))
    return result


def main() -> int:
    try:
        with urllib.request.urlopen(f"{BASE_URL}/openapi.json", timeout=20) as resp:
            live = json.load(resp)
    except (urllib.error.URLError, OSError, ValueError) as exc:
        print(f"Сервис недоступен: {BASE_URL}/openapi.json - {exc}")
        return 2
    if "--update" in sys.argv:
        SNAPSHOT.write_text(json.dumps(live, ensure_ascii=False, indent=1), "utf-8")
        print(f"Снимок обновлен: {SNAPSHOT.relative_to(ROOT)}")
        return 0
    old, new = shape(json.loads(SNAPSHOT.read_text("utf-8"))), shape(live)
    problems = [f"исчезло: {k}" for k in sorted(old.keys() - new.keys())]
    problems += [f"появилось: {k}" for k in sorted(new.keys() - old.keys())]
    problems += [f"изменилось: {k}: было {sorted(old[k])}, стало {sorted(new[k])}"
                 for k in sorted(old.keys() & new.keys()) if old[k] != new[k]]
    for line in problems:
        print(f"  - {line}")
    print(f"Контракт: {'OK, совпадает со снимком' if not problems else f'расхождений {len(problems)}'}"
          f" ({len([k for k in new if not k.startswith('schema')])} операций)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
