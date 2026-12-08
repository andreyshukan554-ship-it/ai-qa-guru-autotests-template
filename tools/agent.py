"""Запуск Claude Code с первой доступной моделью: make agent.

Перебирает провайдеров из tools/llm_providers.toml сверху вниз и берет первый,
для которого есть ключ (в окружении или в .env). Локальные (Ollama, LM Studio)
берутся, только если задана модель (OLLAMA_MODEL, LMSTUDIO_MODEL) и сервер отвечает. LLM_PROVIDER=<имя> отключает перебор.

    python tools/agent.py            # выбрать и запустить claude
    python tools/agent.py --which    # только показать выбор, claude не запускать
    python tools/agent.py --list     # все провайдеры и что найдено для каждого
    python tools/agent.py -- -p "..." # аргументы после -- уходят в claude

Ключи на экран не печатаются никогда. Как это работает - docs/models/README.md.
"""
import json
import os
import shutil
import subprocess
import sys
import tomllib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = Path(__file__).with_name("llm_providers.toml")
# Переменные, которыми Claude Code выбирает адрес и модели. Перед запуском чистим,
# чтобы настройки из окружения не смешались с выбранным профилем.
CLAUDE_VARS = ("ANTHROPIC_BASE_URL", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_MODEL",
               "ANTHROPIC_DEFAULT_OPUS_MODEL", "ANTHROPIC_DEFAULT_SONNET_MODEL",
               "ANTHROPIC_DEFAULT_HAIKU_MODEL", "CLAUDE_CODE_SUBAGENT_MODEL")


def load_env() -> dict[str, str]:
    """Окружение + .env. Переменная из окружения важнее .env, как в scripts/run/_env.sh."""
    env = dict(os.environ)
    dotenv = ROOT / ".env"
    if dotenv.exists():
        for raw in dotenv.read_text("utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key, value = key.strip(), value.strip().strip('"').strip("'")
            if value and not env.get(key):
                env[key] = value
    return env


def claude_login() -> bool:
    """Вошел ли пользователь в Claude Code по подписке (claude auth status)."""
    if not shutil.which("claude"):
        return False
    try:
        out = subprocess.run(["claude", "auth", "status", "--json"],
                             capture_output=True, text=True, timeout=15)
        return bool(json.loads(out.stdout).get("loggedIn"))
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
        return False


def server_up(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=3) as resp:
            return resp.status == 200
    except OSError:
        return False


def check(name: str, p: dict, env: dict[str, str]) -> tuple[bool, str]:
    """Можно ли взять провайдера и почему. Второе значение - для --list и подсказок."""
    if p["kind"] == "anthropic":
        if env.get(p["key_env"]):
            return True, f"есть {p['key_env']}"
        if claude_login():
            return True, "вход по подписке (claude auth status)"
        return False, f"нет {p['key_env']} и нет входа: claude auth login"
    if p["kind"] == "local":
        url = env.get(p["url_env"]) or p["base_url"]
        if not env.get(p["model_env"]):
            return False, f"не задан {p['model_env']}"
        if not server_up(url.rstrip("/") + p["health"]):
            return False, f"сервер не отвечает на {url}"
        return True, f"{p['model_env']} задан, сервер отвечает"
    if env.get(p["key_env"]):
        return True, f"есть {p['key_env']}"
    return False, f"нет {p['key_env']}"


def profile(name: str, p: dict, env: dict[str, str]) -> tuple[dict[str, str], list[str], str]:
    """Переменные для claude, дополнительные аргументы и строка для экрана (без ключа)."""
    model = env.get(p.get("model_env", "")) or p.get("model", "")
    out: dict[str, str] = {}
    args: list[str] = []
    if p["kind"] == "anthropic":
        # Свой Anthropic: никаких чужих адресов, модель - по желанию
        if model:
            args = ["--model", model]
        how = "ключ API" if env.get(p["key_env"]) else "подписка"
        return out, args, f"{name} ({how}) | модель: {model or 'по умолчанию Claude Code'}"
    if p["kind"] == "local":
        url = env.get(p["url_env"]) or p["base_url"]
        out.update(ANTHROPIC_BASE_URL=url, ANTHROPIC_AUTH_TOKEN=p["token"], ANTHROPIC_API_KEY="")
        fast = model
        args = ["--model", model]
    else:
        url = env.get(p.get("url_env", "")) or p["base_url"]
        fast = env.get(p.get("fast_model_env", "")) or p.get("fast_model") or model
        out.update(ANTHROPIC_BASE_URL=url, ANTHROPIC_AUTH_TOKEN=env[p["key_env"]], ANTHROPIC_API_KEY="")
    out.update(ANTHROPIC_MODEL=model, ANTHROPIC_DEFAULT_OPUS_MODEL=model,
               ANTHROPIC_DEFAULT_SONNET_MODEL=model, ANTHROPIC_DEFAULT_HAIKU_MODEL=fast,
               CLAUDE_CODE_SUBAGENT_MODEL=fast)
    for key, value in p.get("extra", {}).items():
        out[key] = env.get(key) or value
    return out, args, f"{name} | адрес: {url} | модель: {model} | быстрая: {fast}"


def main() -> int:
    argv = sys.argv[1:]
    extra = argv[argv.index("--") + 1:] if "--" in argv else []
    flags = set(argv[:argv.index("--")] if "--" in argv else argv)
    providers = tomllib.loads(REGISTRY.read_text("utf-8"))
    env = load_env()

    if "--list" in flags:
        for name, p in providers.items():
            ok, why = check(name, p, env)
            mark = "есть " if ok else "нет  "
            print(f"  [{mark}] {name:12} {p['title']} - {why}"
                  + ("" if p.get("checked") else " (не проверено на практике)"))
        return 0

    wanted = env.get("LLM_PROVIDER", "").strip().lower()
    if wanted and wanted not in providers:
        print(f"LLM_PROVIDER={wanted}: такого провайдера нет. Есть: {', '.join(providers)}")
        return 2
    chosen, reasons = None, []
    for name in ([wanted] if wanted else providers):
        ok, why = check(name, providers[name], env)
        reasons.append(f"  {name:12} {why}")
        if ok:
            chosen = name
            break
    if not chosen:
        print("Не нашел ни одной модели для Claude Code:")
        print("\n".join(reasons))
        print("Что сделать: cp .env.example .env и впиши один ключ (где взять - в комментариях),\n"
              "или войди по подписке: claude auth login. Все варианты: make which-model,\n"
              "подробно - docs/models/README.md")
        return 1

    p = providers[chosen]
    extra_env, args, line = profile(chosen, p, env)
    print(f"Профиль: {line}" + ("" if p.get("checked") else " (не проверено на практике)"),
          file=sys.stderr)
    if "--which" in flags:
        return 0
    claude = shutil.which("claude")
    if not claude:
        print("claude не найден: https://code.claude.com/docs/en/setup", file=sys.stderr)
        return 1
    run_env = {k: v for k, v in env.items() if k not in CLAUDE_VARS}
    if p["kind"] != "anthropic":
        run_env.pop("ANTHROPIC_API_KEY", None)
    run_env.update(extra_env)
    # subprocess, а не exec: так одинаково работает на Windows, macOS и Linux
    try:
        return subprocess.run([claude, *args, *extra], env=run_env).returncode
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
