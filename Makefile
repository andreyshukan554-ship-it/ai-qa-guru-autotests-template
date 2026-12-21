# Все команды проекта: make help
-include .env
BOOKSHELF_URL ?= https://qahacking.up.railway.app
export BOOKSHELF_URL

UV := $(shell command -v uv 2>/dev/null)
ifdef UV
PY ?= uv run python
else
PY ?= python3
endif
RESULTS ?= allure-results

.PHONY: help install test test-api test-ui test-bugs lint contract skills adr design trace check report report-open doctor audit reads agent which-model

help: ## Показать цели
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-12s %s\n", $$1, $$2}'

install: ## Зависимости Python, браузер Chromium и Allure 3
ifdef UV
	uv sync
else
	python3 -m pip install -r requirements.txt
endif
	$(PY) -m playwright install chromium
	@command -v npm >/dev/null && npm install --silent || echo "Node.js не найден: отчет Allure 3 будет недоступен (https://nodejs.org)"

test: ## Все тесты, результаты для Allure в allure-results/
	$(PY) -m pytest --alluredir=$(RESULTS) $(ARGS)

test-api: ## Только API
	$(PY) -m pytest tests/api --alluredir=$(RESULTS) $(ARGS)

test-ui: ## Только UI (с браузером: ARGS="--headed --slowmo 500")
	$(PY) -m pytest tests/ui --alluredir=$(RESULTS) $(ARGS)

test-bugs: ## Тесты на известные баги сервиса (красные, пока баг не исправлен)
	$(PY) -m pytest -m known_bug --alluredir=$(RESULTS) $(ARGS)

lint: ## Линтер тестов + самопроверка на tests/_bad_examples
	$(PY) tools/lint_tests.py
	$(PY) tools/lint_tests.py tests/_bad_examples --expect

contract: ## Сравнить снимок specs/openapi.json с живым сервисом
	$(PY) tools/check_contract.py

skills: ## Проверить скиллы и симлинк .claude/skills
	$(PY) tools/check_skills.py

adr: ## Решения docs/adr: формат, поле "Чем проверяется", индекс
	$(PY) tools/check_adr.py

design: ## Формат тест-дизайна и трассировки во всех specs/features/
	@for d in specs/features/*/; do echo "$$d"; $(PY) .agents/skills/test-design/scripts/check_design.py $$d || exit 1; done

trace: ## Покрытие требований тестами: какие BS-x чем проверены
	$(PY) tools/trace.py

check: skills adr design lint trace test ## Все проверки разом (контракт - отдельно: make contract)

report: ## Отчет Allure 3 из allure-results/ и открыть его
	npx allure generate $(RESULTS)
	npx allure open

report-open: ## Открыть уже собранный отчет
	npx allure open

doctor: ## Проверить окружение и доступность стенда
	@$(PY) tools/doctor.py

audit: ## Тексты для агента: сколько их и что всегда в контексте
	$(PY) tools/audit_instructions.py

reads: ## Что агент реально читал в сессиях Claude Code
	$(PY) tools/session_reads.py

agent: ## Claude Code с первой доступной моделью (ключ из .env или вход). Аргументы: ARGS="-p ..."
	@$(PY) tools/agent.py -- $(ARGS)

which-model: ## Какую модель выберет make agent и почему, без запуска
	@$(PY) tools/agent.py --list
	@$(PY) tools/agent.py --which
