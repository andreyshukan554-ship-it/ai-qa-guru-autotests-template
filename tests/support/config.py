"""Настройки прогона. Все - из окружения или .env, значения по умолчанию - публичный тренажер."""
import os

BASE_URL = (os.environ.get("BOOKSHELF_URL") or "https://qahacking.up.railway.app").rstrip("/")
TIMEOUT_S = float(os.environ.get("BOOKSHELF_TIMEOUT") or "20")
# Префикс тестовых данных: по нему видно, что запись создал автотест, и ее можно удалить
DATA_PREFIX = os.environ.get("TEST_DATA_PREFIX") or "autotest"
