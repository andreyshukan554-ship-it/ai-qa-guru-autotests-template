# Автотесты UI + API, готовые к работе с AI-агентом

[![tests](https://github.com/yugoru/qaguru-ai-autotests-template/actions/workflows/tests.yml/badge.svg)](https://github.com/yugoru/qaguru-ai-autotests-template/actions/workflows/tests.yml)
[![Allure 3](https://img.shields.io/badge/отчет-Allure%203-orange)](https://yugoru.github.io/qaguru-ai-autotests-template/)
![Python](https://img.shields.io/badge/python-3.12+-blue)
![Playwright](https://img.shields.io/badge/UI-Playwright-2EAD33)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Шаблон проекта автотестов курса QA.GURU "AI-First QA Engineer". Тестов здесь мало специально. Главное - как устроено рабочее пространство: где лежат требования и спеки, правила для агента, скиллы, проверки и отчеты, чтобы агент писал тесты, которые проверяют требования, а не просто зеленеют.

Тесты идут против живого публичного сервиса [BookShelf API Trainer](https://qahacking.up.railway.app): REST API со [Swagger](https://qahacking.up.railway.app/docs) и [витрина](https://qahacking.up.railway.app/library), которую рисует тот же API. Поднимать ничего не нужно. Свежий отчет последнего прогона CI - [на GitHub Pages](https://yugoru.github.io/qaguru-ai-autotests-template/).

Чтобы начать свой проект, нажми **Use this template** вверху страницы.

## Что внутри

| | Что | Где |
|---|---|---|
| 📋 | Требования BS-1..BS-12 и снимок контракта сервиса | [specs/](specs/) |
| 🧭 | Спека фичи -> тест-дизайн -> трассировка -> тесты (SDD) | [specs/features/catalog-filters](specs/features/catalog-filters/) |
| 🤖 | Правила для любого агента в одном месте | [AGENTS.md](AGENTS.md), [tests/AGENTS.md](tests/AGENTS.md) |
| 🧩 | 4 скилла: тест-дизайн, новый тест, разбор падения, ревью | [.agents/skills/](.agents/skills/) |
| 🛡️ | Линтер тестов на 14 правил и хуки Claude Code | [tools/](tools/), [.claude/settings.json](.claude/settings.json) |
| 📏 | Аудит текста для агента и эксперимент: какой текст помогает | [docs/text-audit.md](docs/text-audit.md), [bench/](bench/) |
| 🔌 | Подключение агентов и моделей, включая DeepSeek и Ollama | [docs/connect/](docs/connect/), [docs/models/](docs/models/) |
| 📚 | Где брать готовые скиллы, в том числе для тестировщиков | [docs/skills-catalog.md](docs/skills-catalog.md) |

## Быстрый старт

Нужны Python 3.12+, [uv](https://docs.astral.sh/uv/) (или pip), `make` и Node.js 18+ для отчета Allure 3.

```bash
git clone https://github.com/yugoru/qaguru-ai-autotests-template.git
cd qaguru-ai-autotests-template
make install      # зависимости, Chromium для Playwright, Allure 3
make doctor       # окружение и доступность стенда
make test         # тесты API и UI против живого сервиса
make report       # отчет Allure 3 в браузере
make check        # все проверки: скиллы, тест-дизайн, линтер, покрытие, тесты
```

Без `make`: `uv sync`, `uv run playwright install chromium`, `npm install`, `uv run pytest --alluredir=allure-results`, `npx allure generate allure-results`, `npx allure open`.

## Что проверяют тесты

| Тест | Уровень | Правило | Что показывает |
|---|---|---|---|
| Созданная книга читается по id | API | BS-1 | проверка сути, а не только кода 201 |
| Несуществующая книга - 404 | API | BS-2 | негативный сценарий |
| ISBN из 3 цифр - 422 по полю isbn | API | BS-3 | валидация и разбор тела ошибки |
| limit 0 и 101 - 422 | API | BS-8 | граничные значения, один тест на два случая |
| Фильтр по цене включает границы | API | BS-9 | тест из тест-дизайна фичи `catalog-filters` |
| Поиск находит книгу, созданную через API | UI + API | BS-1, BS-4 | данные готовит API, проверяет UI |
| Книга без остатка - купить нельзя | UI | BS-5 | проверка состояния, а не перевода текста |
| Поиск виден в журнале запросов витрины | UI | BS-6 | связь интерфейса и API |
| Скидка 20% от 1000 - итог 800 | API | BS-7 | **известный баг сервиса**: тест красный |

Правила - в [specs/requirements.md](specs/requirements.md), ожидания берутся оттуда. В сервисе намеренно заложены баги. Тест на баг лежит в `tests/known_bugs/`, в обычный прогон не входит и запускается отдельно: `make test-bugs`. Он остается красным, пока баг не исправят: ожидание под баг не подгоняется.

BS-10, BS-11 и BS-12 оставлены без тестов намеренно: это задания для практики и для замера в `bench/`. `make trace` показывает их как непокрытые.

Стенд общий для всех: каждый тест создает свои данные с префиксом `autotest` и удаляет их после себя.

## От требования к тесту

```
specs/constitution.md             принципы проекта: действуют для любой задачи
specs/requirements.md             правило BS-x: что должно быть
specs/features/<фича>/spec.md     история, критерии приемки, открытые вопросы
        test-design.md            кейсы по техникам: границы, классы, таблица решений
        traceability.md           кейс -> автотест или "без автотеста, почему"
tests/.../test_*.py               @pytest.mark.req("BS-x")
make trace                        какие правила покрыты тестами, какие нет
```

Цепочку проще всего посмотреть на готовом образце: [specs/features/catalog-filters](specs/features/catalog-filters/). Как это соотносится со Spec Kit и Kiro - в [specs/README.md](specs/README.md).

## Как здесь работает агент

Слои от просьбы к гарантии:

| Слой | Где | Гарантия |
|---|---|---|
| Правила | `AGENTS.md`, `tests/AGENTS.md`, `tests/ui/AGENTS.md` | просьба: модель может не выполнить |
| Скиллы | `.agents/skills/` | готовая процедура, подгружается по описанию |
| Проверки | линтер, `make design`, `make trace`, `make check`, CI | детерминированно, если запущены |
| Хуки | `.claude/settings.json` | код, который запускает сама обвязка агента |

Скиллы:

| Скилл | Когда срабатывает |
|---|---|
| [test-design](.agents/skills/test-design/) | "придумай кейсы на BS-x", "тест-дизайн фичи" - до кода |
| [create-test](.agents/skills/create-test/) | "напиши тест на BS-x" - API или UI в стиле проекта |
| [triage-failure](.agents/skills/triage-failure/) | "почему упало" - вердикт по каждому падению и черновик бага |
| [review-test](.agents/skills/review-test/) | "проверь тест" - тест это или код, который зеленеет |

Правила и скиллы лежат в одном месте для всех агентов: Claude Code, Codex, Cursor, Antigravity, Copilot, OpenCode, Qwen Code. `CLAUDE.md` - одна строка `@AGENTS.md`, `.claude/skills` - симлинк на `.agents/skills`. Что какой агент читает - [docs/compatibility.md](docs/compatibility.md), как подключить каждый - [docs/connect/](docs/connect/). Уровни правил (личные, проектные, вложенные) - [docs/levels.md](docs/levels.md), карта всех слоев - [docs/map.md](docs/map.md).

Попробуй: открой проект в агенте и попроси "напиши UI-тест на BS-4: поиск по части названия". Агент подхватит скилл `create-test`, напишет тест через Page Object, а хук прогонит линтер после записи файла.

## Текст для агента - это долг

Все, что можно проверить кодом, проверяет код: в `tests/AGENTS.md` остались только пять суждений, которые линтер проверить не может. Остальное - 14 правил `tools/lint_tests.py`.

```bash
make audit        # сколько текста агент получает в каждой сессии и по требованию
make reads        # какие файлы агент реально открывал (по логам Claude Code)
python bench/run_ablation.py --dry-run   # план эксперимента: та же задача с разным набором текста
```

Методика - [docs/text-audit.md](docs/text-audit.md), эксперимент - [bench/README.md](bench/README.md).

## Модели

Claude Code работает не только с Claude. Впиши в `.env` любой ключ из `.env.example` (DeepSeek, рублевые ProxyAPI, Polza, AITUNNEL, OpenRouter, Kimi, GLM, Qwen и другие) или укажи локальную модель Ollama - и запускай одной командой:

```bash
make which-model   # какие ключи найдены и какую модель возьмет агент, без запуска
make agent         # Claude Code с первой доступной моделью
```

`make agent` перебирает провайдеров по порядку и берет первый, для которого есть ключ. Нужен конкретный - `LLM_PROVIDER=deepseek make agent`. Как работает перебор, что делать, если ключей несколько, и почему YandexGPT и GigaChat напрямую не подключаются - [docs/models/README.md](docs/models/README.md).

Старые профили `scripts/run/claude-*.sh` тоже работают.

## Готовые скиллы

Не все нужно писать самому. [docs/skills-catalog.md](docs/skills-catalog.md) - проверенный список источников: официальные наборы, каталоги, скиллы для тестировщиков (Allure, Playwright, тест-стратегия) и пять вопросов перед установкой чужого скилла. Пример личного скилла - стайлгайд Allure-аннотаций [allure-ru](examples/personal-skills/).

## Отчет Allure 3

Каждый запрос API - шаг с вложениями "Запрос" и "Ответ", у UI-теста при падении - скриншот страницы. Номера правил BS-x - теги теста.

```bash
make report                  # собрать и открыть
npx allure agent --help      # режим для анализа прогона AI-агентом
```

В CI отчет собирается после каждого прогона и публикуется на GitHub Pages; известные баги в нем видны как красные тесты в разделе "Учебные баги".

## Карта репозитория

```
AGENTS.md                  правила для любого AI-агента: команды, границы, когда задача готова
CLAUDE.md                  одна строка @AGENTS.md - адаптер для Claude Code
.agents/skills/            скиллы: test-design, create-test, triage-failure, review-test
.claude/
  skills -> ../.agents/skills   симлинк: Claude Code читает скиллы только отсюда
  settings.json            хуки: запрет commit/push агентом, линтер после записи теста
specs/
  constitution.md          принципы проекта
  requirements.md          правила BS-1..BS-12 - источник ожиданий
  features/                спеки фич с тест-дизайном и трассировкой
  openapi.json             снимок контракта; make contract сверяет его с живым API
tests/
  AGENTS.md                что делает автотест тестом (только то, что не ловит линтер)
  api/  ui/                тесты; ui/AGENTS.md - правила для Playwright
  known_bugs/              тесты на известные баги сервиса (make test-bugs)
  support/                 клиент API, фабрика данных с уборкой, Page Object витрины
  _bad_examples/           плохие тесты, на которых проверяется линтер
tools/
  lint_tests.py            14 правил для тестов (T001-T014)
  trace.py                 покрытие требований тестами
  check_skills.py          у каждого скилла есть триггеры и "НЕ используй для"
  check_contract.py        изменился ли API сервиса с момента снимка
  audit_instructions.py    сколько текста видит агент
  session_reads.py         что агент реально читал
  hooks/                   скрипты хуков
bench/                     эксперимент: помогает ли агенту текст
docs/
  map.md  levels.md        карта слоев и уровни правил
  compatibility.md         что какой агент читает
  connect/  models/        подключение агентов и моделей
  text-audit.md            методика аудита текста
  skills-catalog.md        где брать готовые скиллы
tools/agent.py             make agent: автовыбор модели, список провайдеров - tools/llm_providers.toml
scripts/run/               профили запуска Claude Code с разными моделями
examples/personal-skills/  пример личного скилла (allure-ru)
allurerc.mjs               настройки отчета Allure 3
.github/workflows/         CI: проверки и тесты на каждый push и каждую ночь, отчет на Pages
```

## Свой проект на этом шаблоне

1. **Use this template** -> новый репозиторий.
2. `BOOKSHELF_URL` в `.env` - адрес своего стенда; клиент и Page Object в `tests/support/` - под свой продукт.
3. Требования - в `specs/requirements.md` со своими номерами (`ABC-1`): линтер, `make trace` и `make design` принимают любой префикс.
4. Принципы - в `specs/constitution.md`, первая фича - по образцу `specs/features/catalog-filters/`.
5. Снимок контракта - `python tools/check_contract.py --update` (скрипт берет `<BOOKSHELF_URL>/openapi.json`; другой путь - поправь в скрипте).
6. Удали тесты BookShelf и `tests/known_bugs/`, оставь структуру, правила и проверки.

Все команды: `make help`.

## Лицензия и авторство

MIT, см. [LICENSE](LICENSE). Шаблон курса QA.GURU "AI-First QA Engineer". Стенд - BookShelf API Trainer из [QAHacking](https://qahacking.ru/). Скилл allure-ru - [yugoru/allure-styleguide-ru](https://github.com/yugoru/allure-styleguide-ru), MIT.
