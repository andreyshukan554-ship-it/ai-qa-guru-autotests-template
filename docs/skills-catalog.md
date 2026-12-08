# Где брать готовые скиллы

Список проверен 7 декабря 2026: каждая ссылка открыта, команда установки взята со страницы проекта. Каталоги быстро меняются, поэтому перед установкой сверь команду с README источника.

Скиллы во всех источниках ниже - в одном формате: папка с `SKILL.md` (стандарт [Agent Skills](https://agentskills.io)). Поэтому скилл, сделанный для одного агента, обычно работает и в других. Куда класть папку для каждого агента - [compatibility.md](compatibility.md).

## Сначала безопасность

Скилл - это инструкции, которые агент выполнит, и часто скрипты в `scripts/`. Ставить чужой скилл - то же самое, что запускать чужой код.

- **Читай `SKILL.md` и `scripts/` перед установкой.** Об этом прямо пишет README официального репозитория Anthropic.
- Каталоги и awesome-списки - агрегаторы: каждый скилл в них никто не проверяет. Звезды на GitHub - популярность, а не аудит.
- Бери конкретную версию: склонируй репозиторий или скопируй папку с известного коммита, а не "последнюю".
- Осторожно с флагами `--yes` и глобальной установкой (`-g`, `--global`): скилл попадет во все твои проекты без вопросов.
- После установки проверь описание: `python tools/check_skills.py` покажет, есть ли у скилла триггеры и "НЕ используй для".

## Общие: стандарт, официальные наборы, каталоги

| Источник | Что внутри | Как поставить |
|---|---|---|
| [agentskills.io](https://agentskills.io) | Спецификация формата: структура папки, `SKILL.md`, progressive disclosure, какие клиенты поддерживают | не источник скиллов, а описание стандарта |
| [anthropics/skills](https://github.com/anthropics/skills) | Официальные примеры Anthropic: docx, pdf, pptx, xlsx, frontend-design, mcp-builder, skill-creator, webapp-testing и другие. Помечены как примеры для обучения | Claude Code: `/plugin marketplace add anthropics/skills`, затем `/plugin install example-skills@anthropic-agent-skills` |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | Официальный маркетплейс плагинов Claude Code, в том числе сторонних | `/plugin install <имя>@claude-plugins-official` или `/plugin` -> Discover |
| [skills.sh](https://skills.sh) | Каталог Vercel с рейтингом по числу установок. Работает с Claude Code, Codex, Cursor, Copilot | `npx skills add <owner/repo>` |
| [vercel-labs/skills](https://github.com/vercel-labs/skills) | CLI `skills`: ставит, ищет, обновляет и удаляет скиллы для 70+ агентов. Нужен Node 22.20+ | `npx skills find <запрос>`, `npx skills add <owner/repo>` |
| [obra/superpowers](https://github.com/obra/superpowers) | Методология разработки: brainstorming, writing-plans, test-driven-development, systematic-debugging, code review, verification-before-completion | Claude Code: `/plugin install superpowers@claude-plugins-official`. Codex: `/plugins`, поиск "superpowers". Cursor: `/add-plugin superpowers` |
| [openai/skills](https://github.com/openai/skills) | Каталог скиллов для Codex. На странице помечен как устаревший, ведет в новый репозиторий плагинов OpenAI | в Codex: `$skill-installer <имя>` |
| [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills) | Список 1000+ скиллов по вендорам (Anthropic, Microsoft, Vercel, Stripe, Sentry, Trail of Bits) и от сообщества | только ссылки, установка по каждому скиллу |

## Для тестировщиков

| Источник | Что внутри | Как поставить |
|---|---|---|
| [allure-ru](https://github.com/yugoru/allure-styleguide-ru) | Стайлгайд русскоязычных Allure-аннотаций: заголовки, описания, шаги, лейблы. pytest, JUnit 5, TestNG, allure-playwright. Копия с инструкцией - в [examples/personal-skills](../examples/personal-skills/) | личный скилл: скопировать папку в `~/.claude/skills/` или `~/.agents/skills/`, команды - в README примера |
| [allure-framework/skills](https://github.com/allure-framework/skills) | Официальные скиллы Allure: настройка отчетов, настройка агентского режима, `allure-agent-mode` - писать, ревьюить и отлаживать тесты по данным отчета | `npx -y skills add allure-framework/skills --agent claude-code --skill '*' --full-depth` |
| [Playwright Test Agents](https://playwright.dev/docs/test-agents) | Три агента от Playwright: planner исследует приложение и пишет план в `specs/`, generator превращает план в тесты, healer чинит упавшие | `npx playwright init-agents --loop=claude` (есть `--loop=codex`, `--loop=opencode`, `--loop=vscode`) |
| [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli) | CLI для агентов со скиллом: запуск и отладка тестов, моки, трейсы, генерация тестов. По README экономнее по токенам, чем Playwright MCP | `npm install -g @playwright/cli@latest`, затем `playwright-cli install --skills=agents` (в `.agents/skills`) |
| [anthropics/skills: webapp-testing](https://github.com/anthropics/skills/tree/main/skills/webapp-testing) | Тестирование локального веб-приложения через Playwright: скриншоты, логи браузера, запуск сервера скриптом | из маркетплейса `anthropics/skills`, см. выше |
| [obra/superpowers](https://github.com/obra/superpowers/tree/main/skills) | test-driven-development (с разделом про антипаттерны тестов), systematic-debugging, requesting- и receiving-code-review | плагин superpowers, см. выше |
| [petrkindlmann/qa-skills](https://github.com/petrkindlmann/qa-skills) | Самый широкий QA-набор: 50 скиллов - test-strategy, risk-based-testing, exploratory-testing, api-testing, contract-testing, playwright-automation, bug-reproduction, test-reliability | `npx skills add petrkindlmann/qa-skills test-strategy api-testing` (выбираешь нужные) |
| [neonwatty/qa-skills](https://github.com/neonwatty/qa-skills) | Плагин Claude Code: генераторы пользовательских сценариев, перевод сценариев в Playwright, smoke-, UX- и security-аудиторы | `claude plugin marketplace add neonwatty/qa-skills`, затем `claude plugin install qa-skills@neonwatty-qa` |
| [qaskills.sh](https://qaskills.sh) ([репозиторий](https://github.com/PramodDutta/qaskills)) | Каталог QA-скиллов от The Testing Academy: Playwright E2E, генерация API-тестов из OpenAPI. Сайт заявляет 450+ скиллов, в README репозитория - 20 | `npx @qaskills/cli add playwright-e2e` |
| [trailofbits/skills](https://github.com/trailofbits/skills) | Набор по безопасности, в нем тестовые плагины: property-based testing (Hypothesis), mutation testing, фаззинг | `/plugin marketplace add trailofbits/skills`, затем `/plugin menu` |

**Чего не нашли.** Отдельного известного скилла именно по тест-дизайну (классы эквивалентности, граничные значения, таблицы решений) нет. Ближе всего - test-strategy и risk-based-testing из petrkindlmann/qa-skills. Поэтому в этом репозитории свой: [.agents/skills/test-design](../.agents/skills/test-design/).

## Как выбрать: разбор на примере

Чужой скилл стоит брать, если он решает задачу, которую ты повторяешь, и не спорит с правилами проекта. Пять вопросов перед установкой:

1. **Триггер.** Есть ли в `description` фразы, по которым агент его подхватит, и раздел "НЕ используй для"? Без этого скилл либо молчит, либо срабатывает не к месту.
2. **Пересечение.** Нет ли у тебя уже скилла на то же самое? Два скилла с похожими описаниями путают агента. Например, `allure-agent-mode` и наш `triage-failure` оба разбирают упавший прогон - выбери один.
3. **Стек.** Совпадает ли с твоим? Скилл для Cypress в проекте на Playwright научит агента лишнему.
4. **Скрипты.** Что делают файлы в `scripts/`, куда ходят по сети, что пишут на диск?
5. **Уровень.** Нужен в одном проекте - кладешь в репозиторий (`.agents/skills/`), во всех твоих - в домашнюю папку. Подробно - [levels.md](levels.md).

Что из списка попробовать тестировщику первым:

- **allure-ru** - если отчеты на русском: заголовки и шаги становятся читаемыми для всей команды.
- **Playwright Test Agents** - если есть UI: план, генерация и починка тестов из коробки.
- **superpowers: systematic-debugging** - разбор падения по шагам вместо "поправлю ожидание".
- **petrkindlmann/qa-skills: test-strategy** - если нужно спланировать тестирование фичи, а не только написать тест.
