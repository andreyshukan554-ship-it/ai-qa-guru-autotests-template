# Модели

Claude Code - это обвязка: агент, инструменты, правила, скиллы, хуки. Модель под ним меняется переменными окружения. Проще всего - `make agent`: он сам найдет ключ и подставит нужные переменные.

## Автовыбор: как это работает

```bash
make which-model   # что найдено и что будет выбрано, claude не запускается
make agent         # запустить Claude Code с выбранной моделью
make agent ARGS='-p "запусти make test-api и коротко расскажи итог"'   # разовый запрос
LLM_PROVIDER=deepseek make agent   # без перебора, конкретный провайдер
```

Что происходит внутри (`tools/agent.py`):

1. **Читает ключи.** Берет переменные окружения и файл `.env` (только строки `KEY=VALUE`, код из него не выполняется). Если переменная есть и там, и там, побеждает окружение.
2. **Перебирает провайдеров** из `tools/llm_providers.toml` сверху вниз и останавливается на первом подходящем:

   | Порядок | Провайдер | Когда берется |
   |---|---|---|
   | 1 | Anthropic | есть `ANTHROPIC_API_KEY` или есть вход по подписке (проверяется командой `claude auth status`) |
   | 2 | DeepSeek | есть `DEEPSEEK_API_KEY` |
   | 3-5 | ProxyAPI, Polza.ai, AITUNNEL (рубли) | есть `PROXYAPI_API_KEY`, `POLZA_API_KEY`, `AITUNNEL_API_KEY` |
   | 6-11 | OpenRouter, Kimi, Z.ai GLM, MiniMax, Qwen, Xiaomi MiMo | есть `OPENROUTER_API_KEY`, `KIMI_API_KEY`, `ZAI_API_KEY`, `MINIMAX_API_KEY`, `DASHSCOPE_API_KEY`, `MIMO_API_KEY` |
   | 12 | Ollama | задан `OLLAMA_MODEL` и Ollama отвечает на `OLLAMA_URL` (по умолчанию `http://localhost:11434`) |
   | 13 | LM Studio | задан `LMSTUDIO_MODEL` и сервер LM Studio отвечает на `LMSTUDIO_URL` (по умолчанию `http://localhost:1234`) |

   Пустой ключ (`DEEPSEEK_API_KEY=`) не считается. Локальная модель без запущенного сервера пропускается, а не роняет запуск.
3. **Подставляет переменные Claude Code** для выбранного провайдера:
   - `ANTHROPIC_BASE_URL` - адрес провайдера;
   - `ANTHROPIC_AUTH_TOKEN` - ключ из найденной переменной;
   - `ANTHROPIC_MODEL`, `ANTHROPIC_DEFAULT_OPUS_MODEL`, `ANTHROPIC_DEFAULT_SONNET_MODEL` - основная модель;
   - `ANTHROPIC_DEFAULT_HAIKU_MODEL`, `CLAUDE_CODE_SUBAGENT_MODEL` - быстрая модель (для субагентов и мелких задач);
   - `ANTHROPIC_API_KEY` очищается, иначе Claude Code может уйти напрямую в Anthropic.

   Для самого Anthropic ничего не подставляется: Claude Code работает как обычно, с ключом или подпиской. Старые значения этих переменных из окружения перед запуском убираются, чтобы профили не смешались.
4. **Печатает выбор** одной строкой: провайдер, адрес, модели. Ключ не печатается никогда. Пометка "не проверено на практике" значит, что профиль собран по документации провайдера, а живой запрос с ключом мы не делали.
5. **Запускает `claude`** с этими переменными. Все, что в `ARGS`, уходит в `claude` как есть.

Ничего не нашлось - скрипт перечислит, чего не хватило у каждого провайдера, и подскажет, что сделать.

**Несколько ключей.** Берется верхний по таблице. Чтобы выбрать другой, задай `LLM_PROVIDER=<имя>` в `.env` или перед командой. Имена - первая колонка `make which-model`. Порядок перебора меняется перестановкой секций в `tools/llm_providers.toml`.

**Своя модель.** У каждого провайдера модели переопределяются в `.env`: `DEEPSEEK_MODEL`, `PROXYAPI_MODEL`, `KIMI_MODEL` и так далее, быстрая - `*_FAST_MODEL`. Имена моделей у провайдеров меняются часто: если провайдер отвечает "model not found", сверь имя со ссылкой `docs` в `tools/llm_providers.toml`.

**Общий `.env` с тренажером.** Имена ключей те же, что в тренажере (`DEEPSEEK_API_KEY`, `PROXYAPI_API_KEY`, `KIMI_API_KEY`...). Ключи из одного проекта можно скопировать в другой как есть.

**Новый провайдер** - новая секция в `tools/llm_providers.toml`: адрес, переменная ключа, модели. Код менять не нужно.

## Почему не любой провайдер

Claude Code говорит только на API Anthropic (формат Messages, адрес `/v1/messages`). Провайдер подходит, если у него есть Anthropic-совместимый адрес. Он есть у всех из таблицы выше, это проверено по их документации 7 декабря 2026.

У YandexGPT (Yandex AI Studio), GigaChat, Cloud.ru, Groq и Gemini такого адреса нет, только OpenAI-совместимый. Напрямую их не подключить. Варианты:
- взять тот же класс моделей через рублевый шлюз из таблицы (ProxyAPI, Polza.ai, AITUNNEL);
- поставить переводчик формата, например LiteLLM, и указать его адрес как `ANTHROPIC_BASE_URL`. Для GigaChat у Сбера есть свой переводчик gpt2giga [2]. Это отдельная настройка, в `make agent` ее нет;
- взять агент, который умеет OpenAI-формат: OpenCode или Qwen Code (ниже).

Особенности провайдеров из их документации:
- DeepSeek советует `CLAUDE_CODE_EFFORT_LEVEL=max` и `CLAUDE_CODE_AUTO_COMPACT_WINDOW=786432`; модель v4-pro не видит картинки.
- OpenRouter гарантирует работу только с моделями Claude; если раньше был вход в Claude Code по подписке, выполни `/logout`.
- AITUNNEL: модели не Claude часто ломают работу с инструментами, модели GigaChat отвечают ошибкой 400.
- Qwen и Xiaomi MiMo: если Claude Code при первом запуске просит войти, добавь `"hasCompletedOnboarding": true` в `~/.claude.json`. Ключ Qwen должен соответствовать тарифу: у Coding Plan свой адрес (`DASHSCOPE_ANTHROPIC_URL` в `.env.example`).
- Ollama: модель должна уметь вызывать инструменты, контекст от 64k.

## Профили по отдельности

Если автовыбор не нужен, остались готовые профили в `scripts/run/`, каждый печатает адрес и модель:

| Способ | Файл | Профиль | Для слабого ноутбука |
|---|---|---|---|
| Anthropic | [anthropic.md](anthropic.md) | `scripts/run/claude-anthropic.sh` | да, считает облако |
| DeepSeek | [deepseek.md](deepseek.md) | `scripts/run/claude-deepseek.sh` | да, считает облако |
| Ollama локально | [ollama-local.md](ollama-local.md) | `scripts/run/claude-ollama.sh` | нет, нужна видеокарта или много памяти |
| Ollama Cloud | [ollama-cloud.md](ollama-cloud.md) | `OLLAMA_MODEL=<модель>:cloud scripts/run/claude-ollama.sh` | да, считает облако |

Важно: Anthropic официально не поддерживает работу Claude Code с моделями не Claude через шлюзы [1]. Профили DeepSeek и Ollama работают, но если что-то сломается, поддержки со стороны Anthropic не будет.

Модели слабее Claude хуже следуют скиллам и хуже работают с инструментами: пропускают шаги, путают аргументы, забывают про "Готово, когда". Для урока это полезно: разница видна на `bench/`.

## OpenCode и Qwen Code

У них модель подключается их собственными настройками, профили `scripts/run/` не нужны:
- OpenCode: объект `providers` в `opencode.jsonc` (в документации V1 - `provider`), команды `/connect` и `/models`, Ollama находится сама на `http://127.0.0.1:11434`. https://opencode.ai/docs/providers/
- Qwen Code: `modelProviders` в `settings.json`, переменные `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL`. https://qwenlm.github.io/qwen-code-docs/en/users/configuration/model-providers/

1. https://code.claude.com/docs/en/llm-gateway
2. https://developers.sber.ru/docs/ru/gigachain/tools/utilities/gpttogiga-proxy-server
