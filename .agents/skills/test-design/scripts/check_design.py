"""Проверка формата test-design.md и traceability.md в папке фичи.

Запуск: python .agents/skills/test-design/scripts/check_design.py specs/features/<фича>
Коды выхода: 0 - формат в порядке, 1 - есть проблемы, 2 - нет файлов.
"""
import re
import sys
from pathlib import Path

TECHNIQUES = {"классы эквивалентности", "граничные значения", "таблица решений",
              "переходы состояний"}
ROW = re.compile(r"^\|\s*(TD-[A-Z]+-\d{2,})\s*\|([^|]*)\|([^|]*)\|")


def repo_root(start: Path) -> Path:
    for path in [start, *start.parents]:
        if (path / "specs" / "requirements.md").exists():
            return path
    return Path.cwd()


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    feature = Path(sys.argv[1])
    design, trace = feature / "test-design.md", feature / "traceability.md"
    if not design.exists():
        print(f"Нет файла {design}")
        return 2
    root = repo_root(feature.resolve())
    known = set(re.findall(r"^### ([A-Z]+-\d+)\.", (root / "specs/requirements.md").read_text("utf-8"), re.M))
    text = design.read_text("utf-8")
    problems, ids, covered = [], [], set()

    if not re.search(r"^#+ .*Пробелы и допущения", text, re.M):
        problems.append("test-design.md: нет раздела 'Пробелы и допущения'")
    for line in text.splitlines():
        match = ROW.match(line)
        if not match:
            continue
        case_id, brs, technique = match.group(1), match.group(2), match.group(3).strip().lower()
        ids.append(case_id)
        refs = [r for r in re.findall(r"\b[A-Z]+-\d+\b", brs) if not r.startswith("TD-")]
        if not refs:
            problems.append(f"{case_id}: нет ссылки на правило")
        for ref in refs:
            covered.add(ref)
            if ref not in known:
                problems.append(f"{case_id}: {ref} нет в specs/requirements.md")
        if technique not in TECHNIQUES:
            problems.append(f"{case_id}: неизвестная техника '{technique}'")
    if not ids:
        problems.append("test-design.md: не найдено ни одного кейса вида | TD-ФИЧА-NN | BS-x | техника |")
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        problems.append(f"{dup}: ID повторяется")

    if not trace.exists():
        problems.append("нет traceability.md")
    else:
        trace_text = trace.read_text("utf-8")
        for ref in sorted(covered):
            if ref not in trace_text:
                problems.append(f"traceability.md: нет {ref}")
        for case_id in sorted(set(re.findall(r"TD-[A-Z]+-\d{2,}", trace_text)) - set(ids)):
            problems.append(f"traceability.md: кейса {case_id} нет в test-design.md")
        for case_id in sorted(set(ids) - set(re.findall(r"TD-[A-Z]+-\d{2,}", trace_text))):
            problems.append(f"traceability.md: нет кейса {case_id}")
        test_code = "\n".join(p.read_text("utf-8") for p in (root / "tests").rglob("test_*.py")
                              if "_bad_examples" not in p.parts)
        for name in sorted(set(re.findall(r"\b(test_\w+)(?![\w.])", trace_text))):
            if f"def {name}(" not in test_code:
                problems.append(f"traceability.md: автотеста {name} нет в tests/")

    for line in problems:
        print(f"- {line}")
    print(f"Кейсов: {len(ids)}, правил: {len(covered)}, проблем: {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
