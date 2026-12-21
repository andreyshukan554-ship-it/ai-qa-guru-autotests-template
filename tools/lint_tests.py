"""Детерминированные проверки автотестов. Правила описаны в tests/AGENTS.md.

Запуск:
  python tools/lint_tests.py [пути...]      по умолчанию tests/ без tests/_bad_examples
  python tools/lint_tests.py --json         вывод в JSON
  python tools/lint_tests.py --expect PATH  самопроверка: найдены ровно те нарушения,
                                            что указаны в комментариях "# expect: T001"
Коды выхода: 0 - нарушений нет, 1 - есть нарушения, 2 - ошибка запуска или разбора файла.
"""
import argparse
import ast
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIREMENTS = ROOT / "specs" / "requirements.md"

RULES = {
    "T001": "sleep в тесте (time.sleep, page.wait_for_timeout): жди состояние через expect, а не время",
    "T002": "assert с константой (assert True, assert 1): проверка ничего не проверяет",
    "T003": "try/except в тесте глушит падение: для ожидаемой ошибки - pytest.raises или код ответа",
    "T004": "нет маркера @pytest.mark.req(\"BS-x\")",
    "T005": "маркер req ссылается на правило, которого нет в specs/requirements.md",
    "T006": "в тесте нет ни одной проверки (assert, expect, pytest.raises, assert_*-хелпер)",
    "T007": "условная логика в тесте (if): один тест - один сценарий, варианты через parametrize",
    "T008": "запрещенное слово или символ в заголовке Allure",
    "T009": "заголовок Allure не по формуле \"Объект: условие - результат\"",
    "T010": "запрос мимо клиента api: httpx или requests прямо в тесте (шаги Allure теряются)",
    "T011": "нет заголовка @allure.title",
    "T012": "assert с or: тест проходит при любом из вариантов и прячет падение",
    "T013": "id-литерал в вызове api: тест зависит от чужих данных, свои - через фикстуру books",
    "T014": "XPath в локаторе: локаторы - по id, роли или тексту (tests/ui/AGENTS.md)",
    "T015": "больше одного действия в тесте (R6): один тест - один вызов API на изменение "
            "или одно действие в UI",
    "T016": "сравнение всего ответа целиком (json() == {...}): проверяй поля из требования, "
            "а не весь JSON (ADR-0005)",
}

# --- R6: что считается действием теста, а что подготовкой или проверкой ---
# Действие в API-тесте - вызов клиента, который МЕНЯЕТ данные на стенде.
# Чтение (get_book, list_books, search_books, discount) - это проверка результата
# (например, перечитать книгу после создания требует R4) или подготовка, поэтому
# в список не входит.
API_ACTIONS = {"create_book", "delete_book", "login"}
# Методы Page Object, которые действием НЕ являются: навигация на страницу (open)
# и геттеры локаторов - они нужны, чтобы сформулировать expect, а не чтобы
# изменить состояние. Все остальные вызовы методов Page Object считаются действиями.
PO_ACCESSORS = {"open", "card", "buy_button", "log_row"}
# Сырые действия Playwright прямо в тесте (если тест обходится без Page Object).
# page.goto сюда не входит: переход на страницу - подготовка, а не действие.
PAGE_ACTIONS = {"click", "dblclick", "fill", "check", "uncheck", "select_option",
                "press", "tap", "drag_to", "type"}
# Вызовы клиента, где первый аргумент - id корзины или товара
ID_CALLS = {"get_book", "delete_book"}
# id для проверки "не найдено" заведомо больше любого id из каталога и фабрик
NOT_FOUND_ID_MIN = 100_000_000

FORBIDDEN_TITLE = [
    "корректн", "правильн", "успешн", "проверка", "проверить", "работает", "тест ", "test",
    "->", "→", "—", "–", "«", "»",
]
TITLE_RE = re.compile(r"^[^:]+: .+ - .+$")


@dataclass
class Violation:
    path: str
    line: int
    test: str
    rule: str
    message: str


def known_rules() -> set[str]:
    if not REQUIREMENTS.exists():
        return set()
    return set(re.findall(r"^### ([A-Z]+-\d+)\.", REQUIREMENTS.read_text("utf-8"), re.M))


def dotted(node: ast.AST) -> str:
    if isinstance(node, ast.Call):
        node = node.func
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
    return ".".join(reversed(parts))


def req_ids(func: ast.FunctionDef) -> list[str] | None:
    """Правила из маркеров req или None, если маркера нет."""
    found = None
    for deco in func.decorator_list:
        if dotted(deco).endswith("mark.req") and isinstance(deco, ast.Call):
            found = (found or []) + [a.value for a in deco.args
                                     if isinstance(a, ast.Constant) and isinstance(a.value, str)]
    return found


def allure_titles(func: ast.FunctionDef) -> list[tuple[int, str]]:
    titles = []
    for deco in func.decorator_list:
        if dotted(deco) == "allure.title" and isinstance(deco, ast.Call) and deco.args:
            arg = deco.args[0]
            if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                titles.append((deco.lineno, arg.value))
    return titles


def has_check(func: ast.FunctionDef) -> bool:
    for node in ast.walk(func):
        if isinstance(node, ast.Assert):
            return True
        if isinstance(node, ast.Call):
            name = dotted(node).rsplit(".", 1)[-1]
            if name in ("raises", "expect") or name.startswith(("assert_", "expect_")):
                return True
    return False


def page_objects(func: ast.FunctionDef) -> set[str]:
    """Имена переменных, которым присвоен Page Object: `library = LibraryPage(page).open()`.

    Нужно, чтобы отличить действие в UI (library.search(...)) от вызова любого
    другого объекта: договоренность проекта - действия над страницей идут только
    через Page Object (tests/ui/AGENTS.md).
    """
    names = set()
    for node in ast.walk(func):
        if not (isinstance(node, ast.Assign) and isinstance(node.value, ast.Call)):
            continue
        value = node.value
        # Разматываем цепочку вида LibraryPage(page).open(): внутри нее - конструктор
        while isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute) \
                and value.func.attr == "open":
            value = value.func.value
        # Конструктор Page Object узнаем по имени класса на "Page" (LibraryPage и т.п.)
        if isinstance(value, ast.Call) and isinstance(value.func, ast.Name) \
                and value.func.id.endswith("Page"):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    names.add(target.id)
    return names


def test_actions(func: ast.FunctionDef, pages: set[str]) -> list[tuple[int, str]]:
    """Действия теста (R6) в порядке следования: (строка, имя вызова)."""
    actions = []
    for node in ast.walk(func):
        if not isinstance(node, ast.Call):
            continue
        name = dotted(node)
        parts = name.split(".")
        # api.create_book(...) и другие мутирующие вызовы клиента
        if len(parts) >= 2 and parts[0] == "api" and parts[-1] in API_ACTIONS:
            actions.append((node.lineno, name))
        # library.search(...) - вызов метода Page Object, кроме навигации и геттеров.
        # Цепочки вида library.card("t").locator(...) сюда не попадают: dotted()
        # для них возвращает только последнее звено без имени переменной.
        elif len(parts) == 2 and parts[0] in pages and parts[1] not in PO_ACCESSORS:
            actions.append((node.lineno, name))
        # page.click(...) и т.п. - сырое действие Playwright прямо в тесте
        elif len(parts) == 2 and parts[0] == "page" and parts[1] in PAGE_ACTIONS:
            actions.append((node.lineno, name))
    return sorted(actions)


def check_test(path: str, func: ast.FunctionDef, rules: set[str]) -> list[Violation]:
    out = []

    def add(line: int, rule: str, extra: str = "") -> None:
        out.append(Violation(path, line, func.name, rule, RULES[rule] + (f": {extra}" if extra else "")))

    for node in ast.walk(func):
        if isinstance(node, ast.Call) and (dotted(node) in {"time.sleep", "sleep", "asyncio.sleep"}
                                           or dotted(node).endswith("wait_for_timeout")):
            add(node.lineno, "T001")
        elif isinstance(node, ast.Assert) and isinstance(node.test, ast.Constant):
            add(node.lineno, "T002")
        elif isinstance(node, ast.Try):
            add(node.lineno, "T003")
        elif isinstance(node, (ast.If, ast.IfExp)):
            add(node.lineno, "T007")
        if isinstance(node, ast.Assert) and isinstance(node.test, ast.BoolOp) \
                and isinstance(node.test.op, ast.Or):
            add(node.lineno, "T012")
        # ADR-0005: сравнение всего тела ответа со словарем (response.json() == {...})
        # в любую сторону. Такой assert привязан к полям, о которых требование молчит:
        # сервис добавит поле - тест красный при исправном поведении. Обращения к полю
        # (response.json()["price"] == 800) сюда не попадают: слева Subscript, а не вызов .json().
        if isinstance(node, ast.Compare):
            sides = [node.left, *node.comparators]
            whole_body = any(isinstance(s, ast.Call) and dotted(s).endswith(".json")
                             for s in sides)
            if whole_body and any(isinstance(s, ast.Dict) for s in sides):
                add(node.lineno, "T016")
        if isinstance(node, ast.Call):
            name = dotted(node)
            if name.split(".")[0] in {"httpx", "requests"}:
                add(node.lineno, "T010", name)
            elif name.endswith(".locator") or name.endswith("page.locator"):
                for arg in node.args[:1]:
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str) \
                            and arg.value.lstrip().startswith(("//", "xpath=", "(//")):
                        add(node.lineno, "T014", repr(arg.value))
            elif name.startswith("api.") and name.split(".")[-1] in ID_CALLS:
                for arg in node.args[:2]:
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, int) \
                            and arg.value < NOT_FOUND_ID_MIN:
                        add(node.lineno, "T013", f"{name}(..., {arg.value}, ...)")
    ids = req_ids(func)
    if ids is None or not ids:
        add(func.lineno, "T004")
    elif rules:
        for rule_id in ids:
            if rule_id not in rules:
                add(func.lineno, "T005", rule_id)
    if not has_check(func):
        add(func.lineno, "T006")
    # R6: действий больше одного - это уже два теста. Нарушение ставим на строку
    # второго действия и перечисляем все найденные, чтобы было видно, что разнести.
    actions = test_actions(func, page_objects(func))
    if len(actions) > 1:
        add(actions[1][0], "T015", ", ".join(f"{name} (строка {line})" for line, name in actions))
    titles = allure_titles(func)
    if not titles:
        add(func.lineno, "T011")
    for line, title in titles:
        bad = [w for w in FORBIDDEN_TITLE if w in title.lower()]
        if bad:
            add(line, "T008", ", ".join(repr(w) for w in bad))
        if not TITLE_RE.match(title):
            add(line, "T009", repr(title))
    return out


def test_functions(tree: ast.Module):
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
            yield node


def lint_file(path: Path, rules: set[str]) -> list[Violation]:
    tree = ast.parse(path.read_text("utf-8"), filename=str(path))
    rel = str(path.resolve().relative_to(ROOT)) if path.resolve().is_relative_to(ROOT) else str(path)
    result = []
    for func in test_functions(tree):
        result.extend(check_test(rel, func, rules))
    return result


def collect(paths: list[str]) -> list[Path]:
    files = []
    for raw in paths or ["tests"]:
        path = Path(raw)
        if path.is_file():
            files.append(path)
        elif path.is_dir():
            explicit = "_bad_examples" in path.parts
            files.extend(p for p in sorted(path.rglob("*.py"))
                         if explicit or "_bad_examples" not in p.parts)
    return files


def expected(path: Path) -> set[tuple[str, str]]:
    """Ожидаемые нарушения из комментариев '# expect: T001, T004' над тестом."""
    result, pending = set(), []
    for line in path.read_text("utf-8").splitlines():
        match = re.match(r"\s*# expect: (.+)", line)
        if match:
            pending = [code.strip() for code in match.group(1).split(",")]
            continue
        func = re.match(r"\s*(?:async )?def (test\w*)", line)
        if func and pending:
            result.update((func.group(1), code) for code in pending)
            pending = []
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Проверки автотестов (правила T001-T016)")
    parser.add_argument("paths", nargs="*")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--expect", action="store_true",
                        help="сверить найденное с комментариями # expect:")
    args = parser.parse_args()
    rules = known_rules()
    files = collect(args.paths)
    if not files:
        print("Нет файлов для проверки", file=sys.stderr)
        return 2
    violations = []
    try:
        for path in files:
            violations.extend(lint_file(path, rules))
    except SyntaxError as exc:
        print(f"Не разобрать файл: {exc}", file=sys.stderr)
        return 2

    if args.expect:
        want = set().union(*(expected(p) for p in files))
        got = {(v.test, v.rule) for v in violations}
        missed, extra = sorted(want - got), sorted(got - want)
        for test, rule in missed:
            print(f"НЕ НАЙДЕНО: {test} {rule}")
        for test, rule in extra:
            print(f"ЛИШНЕЕ: {test} {rule}")
        print(f"Самопроверка линтера: ожидалось {len(want)}, найдено {len(got)}, "
              f"пропущено {len(missed)}, лишних {len(extra)}")
        return 1 if missed or extra else 0

    if args.json:
        print(json.dumps({"files": len(files), "violations": [asdict(v) for v in violations]},
                         ensure_ascii=False, indent=2))
    else:
        for v in violations:
            print(f"{v.path}:{v.line} {v.test} {v.rule} {v.message}")
        tests = sum(len(list(test_functions(ast.parse(p.read_text("utf-8"))))) for p in files)
        print(f"Файлов: {len(files)}, тестов: {tests}, нарушений: {len(violations)}")
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
