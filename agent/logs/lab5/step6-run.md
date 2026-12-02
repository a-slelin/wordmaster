# Шаг 6. Вывод Windows PowerShell 5.1

Фрагменты первой консоли и вывод второй консоли. Идентификаторы транспортной сессии и локальные пути из traceback опущены.

## Карточка документации

```text
Вы: Найди через search_docs документ по словам «Сиреневый маяк». Какого цвета учебная карточка? Ответь одним предложением и укажи источник.

[шаг 1] оценка до запроса: ~426 ток. (2 сообщений)
[шаг 1] usage: prompt=736, completion=119, оценка/факт = 0.58
  → search_docs({"query":"Сиреневый маяк","limit":5})
MCP tools/call: search_docs
MCP search_docs: isError=false
  ← [2/2] docs/lab6-probe.md: Диагностическая метка «Сиреневый маяк». Цвет учебной карточки — фиолетовый. В примере оформления ответа используется подпись...

[шаг 2] оценка до запроса: ~548 ток. (4 сообщений)
[шаг 2] usage: prompt=851, completion=121, оценка/факт = 0.64

Агент: Учебная карточка фиолетового цвета [docs/lab6-probe.md].

Вы: exit
Сессия сохранена: D:\IdeaProjects\wordmaster\agent\sessions\lab6-doc-1202-223838.json
Пока!
PS D:\IdeaProjects\wordmaster> Remove-Item -LiteralPath $probe
```

## Описание инструмента

```text
Читает до 4000 символов из файла .md или .txt в документации WordMaster.

Диагностическая метка описания инструмента: LAB6-READ-DESC.
```

[Ответ в OpenCode](step6-read-description.png)

## HTTP-сервер и Inspector

```text
INFO:     Started server process [10792]
INFO:     Waiting for application startup.
[12/02/26 22:45:20] INFO     StreamableHTTP session manager started                                                                          streamable_http_manager.py:162
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     127.0.0.1:58845 - "POST /mcp HTTP/1.1" 200 OK
INFO:     127.0.0.1:58846 - "POST /mcp HTTP/1.1" 202 Accepted
INFO:     127.0.0.1:58845 - "GET /mcp HTTP/1.1" 200 OK
INFO:     127.0.0.1:58846 - "POST /mcp HTTP/1.1" 200 OK
INFO:     Shutting down
INFO:     Waiting for application shutdown.
[12/02/26 22:46:34] INFO     StreamableHTTP session manager shutting down                                                                    streamable_http_manager.py:166
INFO:     Application shutdown complete.
INFO:     Finished server process [10792]
```

Последняя строка traceback при остановке через Ctrl+C: `KeyboardInterrupt`.

Во второй консоли:

```powershell
$http = & npx.cmd --yes @modelcontextprotocol/inspector --cli http://127.0.0.1:8000/mcp --transport http --method tools/list --format json
(($http -join "`n" | ConvertFrom-Json).result.tools).name
```

```text
search_docs
read_doc
add_note
```

[Полный ответ tools/list](step6-http-tools.json)

## Сравнение двух новых сессий

```text
$env:SEARCH_IMPL = "keyword"
PS D:\IdeaProjects\wordmaster> $run = Get-Date -Format "MMdd-HHmmss"
PS D:\IdeaProjects\wordmaster> & $python .\agent\agent.py --session "lab6-local-$run"
Новая сессия 'lab6-local-1202-224648' → lab6-local-1202-224648.json
Долговременная память: 0 факт(ов) из memory.json
Агент запущен. Рабочая папка: D:\IdeaProjects\wordmaster\agent\workspace
search_docs: keyword
Для выхода введите 'exit' или нажмите Ctrl+C.

Вы: Найди через search_docs раздел «Защита от перебора». После скольких неудачных попыток входа блокируется вход и на какое время? Укажи источник в формате [файл.md].

[шаг 1] оценка до запроса: ~1433 ток. (2 сообщений)
[шаг 1] usage: prompt=1987, completion=90, оценка/факт = 0.72
  → search_docs({"query":"Защита от перебора неудачные попытки входа блокировка время","limit":5})
  ← [6/7] docs/security.md: ## Защита от перебора После 5 неудачных попыток входа подряд вход для этого email блокируется на 15 минут. Общий лимит API — 6...

[шаг 2] оценка до запроса: ~1880 ток. (4 сообщений)
[шаг 2] usage: prompt=2501, completion=145, оценка/факт = 0.75

Агент: Вход блокируется после **5 неудачных попыток входа подряд** на **15 минут**.

Источник: [docs/security.md]

Вы: exit
Сессия сохранена: D:\IdeaProjects\wordmaster\agent\sessions\lab6-local-1202-224648.json
Пока!
PS D:\IdeaProjects\wordmaster> & $python .\agent\agent_mcp.py --session "lab6-mcp-$run"
MCP tools/list: add_note, read_doc, search_docs
Новая сессия 'lab6-mcp-1202-224648' → lab6-mcp-1202-224648.json
Долговременная память: 0 факт(ов) из memory.json
Агент запущен. Рабочая папка: D:\IdeaProjects\wordmaster\agent\workspace
search_docs: MCP / keyword
Для выхода введите 'exit' или нажмите Ctrl+C.

Вы: Найди через search_docs раздел «Защита от перебора». После скольких неудачных попыток входа блокируется вход и на какое время? Укажи источник в формате [файл.md].

[шаг 1] оценка до запроса: ~432 ток. (2 сообщений)
[шаг 1] usage: prompt=748, completion=120, оценка/факт = 0.58
  → search_docs({"query":"Защита от перебора","limit":5})
MCP tools/call: search_docs
MCP search_docs: isError=false
  ← [2/2] docs/security.md: ## Защита от перебора После 5 неудачных попыток входа подряд вход для этого email блокируется на 15 минут. Общий лимит API — 6...

[шаг 2] оценка до запроса: ~565 ток. (4 сообщений)
[шаг 2] usage: prompt=877, completion=103, оценка/факт = 0.64

Агент: После **5 неудачных попыток входа подряд** вход для этого email блокируется на **15 минут**.

Источник: [docs/security.md]

Вы: exit
Сессия сохранена: D:\IdeaProjects\wordmaster\agent\sessions\lab6-mcp-1202-224648.json
Пока!
```
