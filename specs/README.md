# specs: требования и SDD

Spec-driven development (SDD): сначала спека, потом тесты. Агенту спека нужна не меньше, чем человеку: без нее он угадывает ожидания по тому, что сервис ответил сейчас.

## Что здесь лежит

| Файл | Роль |
|---|---|
| `constitution.md` | непреложные принципы проекта: rules для всего проекта |
| `openapi.json` | снимок контракта сервиса; `make contract` сверяет его с живым API |
| `requirements.md` | правила BS-1..BS-12, источник ожиданий для тестов |
| `features/catalog-filters/spec.md` | спека фичи: истории, критерии приемки Given/When/Then, открытые вопросы |
| `features/catalog-filters/test-design.md` | результат скилла `test-design`: техники и кейсы |
| `features/catalog-filters/traceability.md` | BS -> кейс -> автотест |

## Цепочка на примере фильтров каталога

```
constitution.md          принципы: ожидание из требования, красный тест на баг остается красным
      |
requirements.md          BS-9: min_price и max_price включительно
      |
spec.md                  AC-3: книги по 100, 200 и 300, фильтр 100..200 - в выдаче 100 и 200
      |
test-design.md           TD-CAT-05: граничные значения, цена = min_price -> книга в выдаче
      |                  (скилл test-design, проверка формата - make design)
tests/api/test_catalog.py   test_price_filter_bounds_inclusive, маркер req("BS-9")
      |                  (скилл create-test, проверка - tools/lint_tests.py)
make trace               BS-9: 1 тест; не покрыты: BS-10, BS-11
```

Каждое звено проверяется кодом: `make design` (формат и трассировка тест-дизайна), `make lint` (правила тестов), `make trace` (покрытие требований), `make check` (все вместе).

BS-10 и BS-11 без автотестов намеренно: это практика со скиллом `create-test`. Кейсы для них уже есть в `test-design.md`.

## Инструменты этого подхода

- **GitHub Spec Kit** - набор команд для агента: `constitution`, `specify`, `clarify`, `plan`, `checklist`, `tasks`, `analyze`, `implement`. Конституция лежит в `.specify/memory/constitution.md`, спеки - в `specs/<NNN-имя>/spec.md`. https://github.com/github/spec-kit
- **Kiro** - IDE, в которой спека фичи - это `requirements.md` (в нотации EARS: "WHEN ... THE SYSTEM SHALL ..."), `design.md` и `tasks.md`. https://kiro.dev/docs/specs/feature-specs/

Spec Kit в шаблон не установлен: здесь показана только структура, чтобы было видно, что за этими инструментами стоят обычные markdown-файлы.
