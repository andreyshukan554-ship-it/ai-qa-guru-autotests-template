"""Проверка окружения: make doctor. Код выхода 1, если чего-то обязательного не хватает."""
import importlib
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = (os.environ.get("BOOKSHELF_URL") or "https://qahacking.up.railway.app").rstrip("/")
problems = 0


def line(ok: bool, text: str, hint: str = "", required: bool = True) -> None:
    global problems
    print(f"  [{'OK  ' if ok else ('FAIL' if required else 'WARN')}] {text}"
          + (f" - {hint}" if hint and not ok else ""))
    problems += int(required and not ok)


print("Окружение:")
line(sys.version_info >= (3, 12), f"Python {sys.version.split()[0]}", "нужен 3.12+")
for module in ("pytest", "httpx", "allure", "playwright"):
    try:
        importlib.import_module(module)
        line(True, f"модуль {module}")
    except ImportError:
        line(False, f"модуль {module}", "make install")
try:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        browser.close()
    line(True, "браузер Chromium для Playwright")
except Exception as exc:  # noqa: BLE001
    line(False, "браузер Chromium для Playwright", "make install (playwright install chromium): "
         + str(exc).splitlines()[0][:80])
npx = shutil.which("npx")
line(bool(npx), "Node.js (npx) для Allure 3", "https://nodejs.org, затем npm install", required=False)
if npx:
    has_allure = (ROOT / "node_modules" / ".bin" / "allure").exists()
    line(has_allure, "Allure 3 (node_modules)", "npm install", required=False)
try:
    with urllib.request.urlopen(f"{BASE_URL}/openapi.json", timeout=15) as resp:
        line(resp.status == 200, f"стенд {BASE_URL} отвечает")
except OSError as exc:
    line(False, f"стенд {BASE_URL}", f"недоступен: {exc}")
skills = ROOT / ".claude" / "skills"
line(skills.exists() and any(skills.glob("*/SKILL.md")),
     f".claude/skills ({'симлинк' if skills.is_symlink() else 'копия'})", "sh tools/link-skills.sh")
print("Итог:", "все готово" if not problems else f"проблем: {problems}")
sys.exit(1 if problems else 0)
