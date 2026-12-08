# Плохие тесты

Примеры нарушений правил, которые ловит `tools/lint_tests.py`. Pytest их не запускает (папка исключена в `pyproject.toml`). Над каждым тестом комментарий `# expect:` - какое правило линтер обязан найти. Самопроверка входит в `make check`:

```bash
python tools/lint_tests.py tests/_bad_examples --expect
```
