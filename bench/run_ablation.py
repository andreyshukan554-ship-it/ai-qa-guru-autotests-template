"""Абляция: нужен ли текст для агента? Одна задача, несколько наборов текстов.

Для каждого условия из bench/conditions/ и каждого повтора:
  1. собирает изолированную копию проекта во временной папке; копии отличаются
     только набором текстов для агента (remove, strip_sections, keep_sections);
  2. запускает агента на задаче из bench/task.md командой из bench/ablation.toml;
  3. считает объективные метрики через bench/score.py (lint_tests.py и маркеры req внутри):
     собралось, прошло, нарушения линтера, покрытие правил, пойман ли баг, балл 0-10;
  4. если агент печатает статистику (Claude Code с --output-format json), берет время и стоимость.

Запуск:
  python bench/run_ablation.py --dry-run                 что будет сделано, без запусков
  python bench/run_ablation.py                           все условия, повторы из конфига
  python bench/run_ablation.py --conditions C-minimal --repeats 1
  python bench/report.py bench/results/<файл>.csv        таблица и решение по правилу

Перед прогонами заполни bench/preregistration.md.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "bench"
ALWAYS_REMOVED = ["bench", "examples", "docs/instructor"]  # оценка и чужие скиллы не должны попасть агенту


def load_config(path: Path) -> dict:
    with path.open("rb") as fh:
        return tomllib.load(fh)


def task_prompt(path: Path) -> str:
    """Текст задачи - между первыми двумя строками '---' в bench/task.md."""
    parts = path.read_text("utf-8").split("\n---\n")
    return parts[1].strip() if len(parts) >= 3 else path.read_text("utf-8").strip()


def project_files() -> list[str]:
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout
    return [line for line in out.splitlines() if line]


def sections(text: str) -> list[tuple[str, str]]:
    """Разбить markdown на (заголовок второго уровня, текст). Шапка - с заголовком ''."""
    result, title, buf = [], "", []
    for line in text.splitlines(keepends=True):
        match = re.match(r"## (.+)", line)
        if match:
            result.append((title, "".join(buf)))
            title, buf = match.group(1).strip(), []
        buf.append(line)
    result.append((title, "".join(buf)))
    return result


def strip_sections(text: str, drop: list[str]) -> str:
    return "".join(body for title, body in sections(text) if title not in drop)


def keep_sections(text: str, keep: list[str]) -> str:
    return "".join(body for title, body in sections(text) if title == "" or title in keep)


def build_copy(condition: dict, dest: Path) -> dict:
    """Копия проекта для условия. Возвращает, что изменено (для журнала)."""
    removed = set(condition.get("remove", [])) | set(ALWAYS_REMOVED)
    for rel in project_files():
        if any(rel == r or rel.startswith(r.rstrip("/") + "/") for r in removed):
            continue
        src, dst = ROOT / rel, dest / rel
        if not src.exists() and not src.is_symlink():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_symlink():
            dst.symlink_to(src.readlink())
        else:
            shutil.copy2(src, dst)
    for rel, drop in condition.get("strip_sections", {}).items():
        path = dest / rel
        path.write_text(strip_sections(path.read_text("utf-8"), drop), "utf-8")
    for rel, keep in condition.get("keep_sections", {}).items():
        path = dest / rel
        path.write_text(keep_sections(path.read_text("utf-8"), keep), "utf-8")
    # Свой git-репозиторий: агент видит обычный проект, хуки и git работают как в оригинале
    for cmd in (["git", "init", "-q"], ["git", "add", "-A"],
                ["git", "-c", "user.name=bench", "-c", "user.email=bench@example.invalid",
                 "commit", "-qm", "bench copy"]):
        subprocess.run(cmd, cwd=dest, check=True, capture_output=True)
    return {"removed": sorted(removed), "strip": condition.get("strip_sections", {}),
            "keep": condition.get("keep_sections", {})}


def agent_command(agent: dict, prompt: str) -> list[str]:
    values = {"prompt": prompt, "model": agent.get("model", "")}
    command = [part.format(**values) for part in agent["command"]]
    return [part for part in command if part != ""]


def parse_stats(kind: str, stdout: str) -> dict:
    """Время и стоимость из вывода агента. Сейчас умеет только Claude Code (--output-format json)."""
    if kind != "claude-json":
        return {}
    try:
        data = json.loads(stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {}
    usage = data.get("usage") or {}
    tokens = sum(usage.get(k, 0) or 0 for k in ("input_tokens", "output_tokens",
                                               "cache_creation_input_tokens",
                                               "cache_read_input_tokens"))
    return {"cost_usd": data.get("total_cost_usd", ""), "tokens": tokens or "",
            "duration_s": round((data.get("duration_ms") or 0) / 1000, 1) or "",
            "is_error": data.get("is_error", False)}


def run_one(name: str, condition: dict, repeat: int, config: dict, csv_path: Path,
            keep: bool) -> dict:
    agent, run = config["agent"], config["run"]
    work = Path(tempfile.mkdtemp(prefix=f"ablation-{name}-{repeat}-"))
    build_copy(condition, work)
    prompt = task_prompt(ROOT / run.get("task", "bench/task.md"))
    started = time.monotonic()
    try:
        result = subprocess.run(agent_command(agent, prompt), cwd=work, capture_output=True,
                                text=True, timeout=agent.get("timeout_s", 1800))
        stdout, code = result.stdout, result.returncode
    except subprocess.TimeoutExpired as exc:
        stdout, code = exc.stdout or "", "timeout"
    elapsed = round(time.monotonic() - started, 1)
    (work / "agent-output.txt").write_text(stdout if isinstance(stdout, str) else "", "utf-8")
    stats = parse_stats(agent.get("stats", "none"), stdout if isinstance(stdout, str) else "")
    files = [f for f in run.get("test_files", ["tests/api/test_bench.py"]) if (work / f).exists()]
    args = [sys.executable, str(BENCH / "score.py"), *(files or ["tests/api/test_bench.py"]),
            "--label", name, "--csv", str(csv_path),
            "--cost-usd", str(stats.get("cost_usd", "")), "--tokens", str(stats.get("tokens", "")),
            "--duration-s", str(stats.get("duration_s") or elapsed),
            "--req", *run.get("req", ["BS-10", "BS-12"])]
    score = subprocess.run(args, cwd=work, capture_output=True, text=True)
    status = "ok" if files else "агент не создал файл теста"
    if not keep:
        shutil.rmtree(work, ignore_errors=True)
    return {"condition": name, "repeat": repeat, "agent_exit": code, "seconds": elapsed,
            "status": status, "score_exit": score.returncode,
            "workdir": str(work) if keep else "удалена",
            "score_output": score.stdout[-600:] if score.returncode else ""}


def main() -> int:
    parser = argparse.ArgumentParser(description="Абляция текстов для агента")
    parser.add_argument("--config", default=str(BENCH / "ablation.toml"))
    parser.add_argument("--conditions", nargs="+", help="какие условия (по умолчанию из конфига)")
    parser.add_argument("--repeats", type=int, help="повторов на условие")
    parser.add_argument("--dry-run", action="store_true", help="показать план, ничего не запуская")
    parser.add_argument("--keep", action="store_true", help="не удалять копии проекта после прогона")
    args = parser.parse_args()
    config = load_config(Path(args.config))
    run = config["run"]
    names = args.conditions or run.get("conditions") or sorted(
        p.name for p in (BENCH / "conditions").iterdir() if p.is_dir())
    repeats = args.repeats or run.get("repeats", 3)
    conditions = {n: load_config(BENCH / "conditions" / n / "condition.toml") for n in names}
    prompt = task_prompt(ROOT / run.get("task", "bench/task.md"))

    if args.dry_run:
        print(f"Задача: {prompt[:120]}...")
        print(f"Повторов на условие: {repeats}, всего запусков агента: {repeats * len(names)}")
        for name, cond in conditions.items():
            removed = sorted(set(cond.get("remove", [])) | set(ALWAYS_REMOVED))
            print(f"\n[{name}] {cond.get('title', '')}")
            print(f"  копия проекта во временной папке ablation-{name}-<повтор>-*, без: "
                  + ", ".join(removed))
            for rel, drop in cond.get("strip_sections", {}).items():
                print(f"  {rel}: убрать разделы {drop}")
            for rel, keep in cond.get("keep_sections", {}).items():
                print(f"  {rel}: оставить только разделы {keep}")
            print("  команда: " + " ".join(
                f"'{p}'" if " " in p else p for p in agent_command(config["agent"], "<задача>")))
            print(f"  оценка: bench/score.py {' '.join(run.get('test_files', []))} "
                  f"--label {name} ")
        return 0

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    csv_path = BENCH / "results" / f"ablation-{stamp}.csv"
    log = []
    for repeat in range(1, repeats + 1):  # чередуем условия, чтобы время суток не смещало оценку
        for name in names:
            print(f"[{name} #{repeat}] запускаю агента...", flush=True)
            item = run_one(name, conditions[name], repeat, config, csv_path, args.keep)
            log.append(item)
            print(f"  -> {item['status']}, {item['seconds']} c, код агента {item['agent_exit']}",
                  flush=True)
    (BENCH / "results" / f"ablation-{stamp}.log.json").write_text(
        json.dumps(log, ensure_ascii=False, indent=2), "utf-8")
    print(f"\nРезультаты: {csv_path}\nОтчет: python bench/report.py {csv_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
