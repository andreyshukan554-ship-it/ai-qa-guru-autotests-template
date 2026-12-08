"""Отчет по абляции: условия x прогоны x метрики, медианы и решение по правилу.

Запуск: python bench/report.py bench/results/ablation-<время>.csv [--md] [--config bench/ablation.toml]
Правило решения - из [decision] в bench/ablation.toml (записано в предрегистрации до прогонов):
больший набор текста остается, только если медиана метрики выше меньшего на min_delta.
"""
import argparse
import csv
import statistics
import sys
import tomllib
from pathlib import Path

BENCH = Path(__file__).resolve().parent
METRICS = ["score", "collected", "passed", "failed", "lint_violations", "defect_caught",
           "cost_usd", "duration_s"]


def number(value: str) -> float | None:
    if value in ("", None):
        return None
    if value in ("True", "False"):
        return 1.0 if value == "True" else 0.0
    try:
        return float(value)
    except ValueError:
        return None


def median(values: list[float | None]) -> float | None:
    clean = [v for v in values if v is not None]
    return statistics.median(clean) if clean else None


def fmt(value: float | None) -> str:
    if value is None:
        return "-"
    return str(int(value)) if value == int(value) else f"{value:.2f}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Отчет по абляции")
    parser.add_argument("csv")
    parser.add_argument("--config", default=str(BENCH / "ablation.toml"))
    args = parser.parse_args()
    rows = list(csv.DictReader(open(args.csv, encoding="utf-8")))
    if not rows:
        print("В файле нет прогонов")
        return 2
    with open(args.config, "rb") as fh:
        config = tomllib.load(fh)
    decision = config.get("decision", {})
    metric, delta = decision.get("metric", "score"), float(decision.get("min_delta", 2))
    order = config["run"].get("conditions") or sorted({r["label"] for r in rows})
    order = [c for c in order if any(r["label"] == c for r in rows)]

    print("## Прогоны\n")
    print("| Условие | # | Балл | Собрано | Прошло | Упало | Линтер | Правила | Баг пойман | $ | сек |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for cond in order:
        for i, r in enumerate((r for r in rows if r["label"] == cond), 1):
            print(f"| {cond} | {i} | {r['score']} | {r['collected']} | {r['passed']} | "
                  f"{r['failed']} | {r['lint_violations'] or '-'} | {r['req_covered'] or '-'} | "
                  f"{'да' if r['defect_caught'] == 'True' else 'нет'} | {fmt(number(r.get('cost_usd', '')))} | "
                  f"{r.get('duration_s') or '-'} |")

    medians = {c: {m: median([number(r.get(m, "")) for r in rows if r["label"] == c])
                   for m in METRICS} for c in order}
    print("\n## Медианы\n")
    print("| Условие | Прогонов | " + " | ".join(METRICS) + " |")
    print("|---|---|" + "---|" * len(METRICS))
    for c in order:
        runs = sum(r["label"] == c for r in rows)
        print(f"| {c} | {runs} | " + " | ".join(fmt(medians[c][m]) for m in METRICS) + " |")

    print(f"\n## Решение по правилу\n\nМетрика `{metric}`, порог {fmt(delta)}: больший набор текста "
          "остается, только если его медиана выше хотя бы на порог.\n")
    for bigger, smaller in zip(order, order[1:]):
        a, b = medians[bigger][metric], medians[smaller][metric]
        if a is None or b is None:
            print(f"- {bigger} против {smaller}: недостаточно данных")
            continue
        verdict = (f"оставить {bigger}: медиана выше на {fmt(a - b)}" if a - b >= delta else
                   f"{bigger} пользы не доказал (разница {fmt(a - b)} < {fmt(delta)}): "
                   f"достаточно {smaller}, лишнее убрать или перевести в проверки")
        print(f"- {bigger} ({fmt(a)}) против {smaller} ({fmt(b)}): {verdict}")
    few = [c for c in order if sum(r["label"] == c for r in rows) < 3]
    if few:
        print(f"\nВнимание: меньше 3 прогонов у {', '.join(few)} - вывод ненадежен.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
