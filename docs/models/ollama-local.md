# Ollama, локальная модель

Ollama с версии 0.14 понимает Anthropic Messages API, поэтому Claude Code работает с ней напрямую [1].

**Нужно:** Ollama 0.14+ (`ollama --version`), модель с поддержкой вызова инструментов, контекст от 64k.

**Запуск:**
```bash
ollama pull qwen3.5                      # пример модели из документации Ollama [2]
OLLAMA_MODEL=qwen3.5 scripts/run/claude-ollama.sh
```
Скрипт выставляет `ANTHROPIC_BASE_URL=http://localhost:11434`, `ANTHROPIC_AUTH_TOKEN=ollama`, `ANTHROPIC_API_KEY=""` [2]. Есть и встроенный способ: `ollama launch claude` [2].

**Контекст - главная ловушка.** По умолчанию Ollama дает модели 4k контекста, если видеопамяти меньше 24 ГБ [3]. Claude Code с таким контекстом сразу падает с ошибкой "the prompt is longer than the context length". Для агентов Ollama советует от 64000 [3]. Варианты:
- в приложении Ollama: Settings, ползунок Context length [3];
- при запуске сервера: `OLLAMA_CONTEXT_LENGTH=64000 ollama serve` [3];
- копия модели с большим контекстом, без перезапуска сервера:
  ```bash
  printf 'FROM qwen3.5\nPARAMETER num_ctx 65536\n' > Modelfile
  ollama create qwen3.5-64k -f Modelfile
  OLLAMA_MODEL=qwen3.5-64k scripts/run/claude-ollama.sh
  ```
Проверить: `ollama ps`, столбец CONTEXT [3].

Claude Code не знает размер окна у чужих моделей и предупреждает об этом при старте. Как ему это сообщить - раздел документации [4]; не проверено.

**Слабый ноутбук:** не подходит. Нужна видеокарта или Mac на Apple Silicon с запасом памяти; см. [ollama-cloud.md](ollama-cloud.md).

**Что учесть:** маленькие локальные модели заметно хуже следуют скиллам и путаются в инструментах. Для показа "работает офлайн" - да, для работы - осторожно.

**Проверено:** Linux, Ollama 0.40.21, модель `gemma4:12b` с `num_ctx 65536`: Claude Code через профиль прочитал `AGENTS.md` и ответил на вопрос о командах проекта. С контекстом по умолчанию - ошибка длины контекста.

1. https://ollama.com/blog/claude
2. https://docs.ollama.com/integrations/claude-code
3. https://docs.ollama.com/context-length
4. https://code.claude.com/docs/en/model-config#correct-the-window-for-a-gateway-or-custom-model-id
