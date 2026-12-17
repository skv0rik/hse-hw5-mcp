# ДЗ 5. Поиск аудитории клуба через MCP

Выполнены задания на **10 баллов**.

Сервер и клиент запускались на одной [виртуальной машине Ubuntu в GitHub Actions](https://github.com/skv0rik/hse-hw5-mcp/actions/runs/50073889075). В ответах ниже JSON отформатирован для чтения.

## 4. Проверка ping

Для первого запуска из каталога `starter` сделал копию сервера только с `ping`. В ней пропустил строку регистрации поиска.

```bash
python -m pip install -r requirements.txt
sed '/mcp.tool()(lookup_club_room)/d' server.py > ping_only.py
python ping_only.py --host 127.0.0.1 --port 8000
```

### `initialize`

```bash
curl -sS -i --max-time 15 http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  --data '{"jsonrpc": "2.0", "method": "initialize", "params": {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "club-client", "version": "1.0"}}, "id": 1}'
```

```text
HTTP/1.1 200 OK
```

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "capabilities": {
      "prompts": {
        "listChanged": false
      },
      "resources": {
        "listChanged": false,
        "subscribe": false
      },
      "tools": {
        "listChanged": false
      }
    },
    "protocolVersion": "2025-11-25",
    "serverInfo": {
      "name": "Клубное расписание",
      "version": "0.1.0"
    }
  }
}
```

Сервер подтвердил версию `2025-11-25`. Её же передаю в заголовке `MCP-Protocol-Version` следующих запросов.

### `notifications/initialized`

У уведомления нет `id`. Сервер вернул статус 202 с пустым телом.

```bash
curl -sS -i --max-time 15 http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  --data '{"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}}'
```

```text
HTTP/1.1 202 Accepted
content-length: 0
```

### `tools/list`

```bash
curl -sS -i --max-time 15 http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  --data '{"jsonrpc": "2.0", "method": "tools/list", "params": {}, "id": 2}'
```

```text
HTTP/1.1 200 OK
```

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "description": "Проверить связь с сервером",
        "inputSchema": {
          "properties": {},
          "type": "object",
          "title": "pingArguments"
        },
        "name": "ping",
        "outputSchema": {
          "properties": {
            "result": {
              "title": "Result",
              "type": "string"
            }
          },
          "required": [
            "result"
          ],
          "type": "object",
          "title": "pingOutput"
        }
      }
    ]
  }
}
```

### `tools/call`

В `inputSchema` у `ping` пустой объект `properties` и нет обязательных полей. Поэтому в `arguments` передаю `{}`.

```bash
curl -sS -i --max-time 15 http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  --data '{"jsonrpc": "2.0", "method": "tools/call", "params": {"name": "ping", "arguments": {}}, "id": 3}'
```

```text
HTTP/1.1 200 OK
```

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "text": "pong",
        "type": "text"
      }
    ],
    "isError": false,
    "structuredContent": {
      "result": "pong"
    }
  }
}
```

## 6. Поиск аудитории

В [tools.py](starter/tools.py) перебираю записи из [schedule.json](starter/schedule.json) и сравниваю `club_id` без изменения регистра. При совпадении возвращаю `room`. Если ни одна запись не подошла, возвращаю строку `Клуб не найден`. В [server.py](starter/server.py) зарегистрировал функцию рядом с `ping`.

```bash
python -m unittest discover -s tests -v
```

```text
test_all_clubs (test_lookup.LookupTests.test_all_clubs) ... ok
test_lookup_is_case_sensitive (test_lookup.LookupTests.test_lookup_is_case_sensitive) ... ok
test_unknown_club (test_lookup.LookupTests.test_unknown_club) ... ok
test_ping (test_ping.PingTests.test_ping) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.000s

OK
```

После остановки первой копии запустил сервер с обоими инструментами. В начале каждого сеанса повторял `initialize` и `notifications/initialized` из пункта 4.

```bash
python server.py --host 127.0.0.1 --port 8000
```

### Список инструментов

```bash
curl -sS -i --max-time 15 http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  --data '{"jsonrpc": "2.0", "method": "tools/list", "params": {}, "id": 2}'
```

```text
HTTP/1.1 200 OK
```

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "description": "Проверить связь с сервером",
        "inputSchema": {
          "properties": {},
          "type": "object",
          "title": "pingArguments"
        },
        "name": "ping",
        "outputSchema": {
          "properties": {
            "result": {
              "title": "Result",
              "type": "string"
            }
          },
          "required": [
            "result"
          ],
          "type": "object",
          "title": "pingOutput"
        }
      },
      {
        "description": "Найти аудиторию клуба по точному идентификатору",
        "inputSchema": {
          "properties": {
            "club_id": {
              "title": "Club Id",
              "type": "string"
            }
          },
          "required": [
            "club_id"
          ],
          "type": "object",
          "title": "lookup_club_roomArguments"
        },
        "name": "lookup_club_room",
        "outputSchema": {
          "properties": {
            "result": {
              "title": "Result",
              "type": "string"
            }
          },
          "required": [
            "result"
          ],
          "type": "object",
          "title": "lookup_club_roomOutput"
        }
      }
    ]
  }
}
```

### Поиск по `orbit`

```bash
curl -sS -i --max-time 15 http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  --data '{"jsonrpc": "2.0", "method": "tools/call", "params": {"name": "lookup_club_room", "arguments": {"club_id": "orbit"}}, "id": 3}'
```

```text
HTTP/1.1 200 OK
```

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "text": "Б-204",
        "type": "text"
      }
    ],
    "isError": false,
    "structuredContent": {
      "result": "Б-204"
    }
  }
}
```

### Поиск по `ORBIT`

```bash
curl -sS -i --max-time 15 http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  --data '{"jsonrpc": "2.0", "method": "tools/call", "params": {"name": "lookup_club_room", "arguments": {"club_id": "ORBIT"}}, "id": 4}'
```

```text
HTTP/1.1 200 OK
```

```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {
    "content": [
      {
        "text": "Клуб не найден",
        "type": "text"
      }
    ],
    "isError": false,
    "structuredContent": {
      "result": "Клуб не найден"
    }
  }
}
```

В обоих случаях `isError` равен `false`. Для `ORBIT` поиск отработал успешно и не нашёл такого идентификатора.

## 8. Запуск в Docker

Собрал образ из [Dockerfile](starter/Dockerfile) в каталоге `starter`. Внутри контейнера сервер слушает `0.0.0.0:8000`. На ВМ порт доступен только на `127.0.0.1`.

```bash
docker build -t club-mcp .
docker run --rm -d --name clubs -p 127.0.0.1:8000:8000 club-mcp
docker ps --filter name=clubs
```

```text
CONTAINER ID   IMAGE      COMMAND                  CREATED         STATUS        PORTS                      NAMES
02cadaffb6e3   club-mcp   "python server.py --…"   2 seconds ago   Up 1 second   127.0.0.1:8000->8000/tcp   clubs
```

### Инструменты в контейнере

```bash
curl -sS -i --max-time 15 http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  --data '{"jsonrpc": "2.0", "method": "tools/list", "params": {}, "id": 2}'
```

```text
HTTP/1.1 200 OK
```

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "description": "Проверить связь с сервером",
        "inputSchema": {
          "properties": {},
          "type": "object",
          "title": "pingArguments"
        },
        "name": "ping",
        "outputSchema": {
          "properties": {
            "result": {
              "title": "Result",
              "type": "string"
            }
          },
          "required": [
            "result"
          ],
          "type": "object",
          "title": "pingOutput"
        }
      },
      {
        "description": "Найти аудиторию клуба по точному идентификатору",
        "inputSchema": {
          "properties": {
            "club_id": {
              "title": "Club Id",
              "type": "string"
            }
          },
          "required": [
            "club_id"
          ],
          "type": "object",
          "title": "lookup_club_roomArguments"
        },
        "name": "lookup_club_room",
        "outputSchema": {
          "properties": {
            "result": {
              "title": "Result",
              "type": "string"
            }
          },
          "required": [
            "result"
          ],
          "type": "object",
          "title": "lookup_club_roomOutput"
        }
      }
    ]
  }
}
```

### Проверка поиска

```bash
curl -sS -i --max-time 15 http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  --data '{"jsonrpc": "2.0", "method": "tools/call", "params": {"name": "lookup_club_room", "arguments": {"club_id": "orbit"}}, "id": 3}'
```

```text
HTTP/1.1 200 OK
```

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "text": "Б-204",
        "type": "text"
      }
    ],
    "isError": false,
    "structuredContent": {
      "result": "Б-204"
    }
  }
}
```

## 10. Диалог с ассистентом

Клиент [club-client](client.py) подключается к серверу в контейнере по Streamable HTTP на `http://127.0.0.1:8000/mcp`. Из `tools/list` он передаёт модели Qwen3 4B в Ollama имена, описания и схемы аргументов. Модель выбирает функцию и её аргументы. Клиент отправляет `tools/call` и возвращает результат модели.

```bash
docker run --rm -d --name ollama -p 127.0.0.1:11435:11434 ollama/ollama
docker exec ollama ollama pull qwen3:4b
python client.py chat
```

**Вопрос**

Где встречается клуб с идентификатором orbit?

**Вызов модели**

```json
{
  "id": "call_qgk2rdyj",
  "function": {
    "index": 0,
    "name": "lookup_club_room",
    "arguments": {
      "club_id": "orbit"
    }
  }
}
```

**Запрос клиента и ответ MCP-сервера**

```bash
curl -sS -i --max-time 15 http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  --data '{"jsonrpc": "2.0", "method": "tools/call", "params": {"name": "lookup_club_room", "arguments": {"club_id": "orbit"}}, "id": 3}'
```

```text
HTTP/1.1 200 OK
```

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "text": "Б-204",
        "type": "text"
      }
    ],
    "isError": false,
    "structuredContent": {
      "result": "Б-204"
    }
  }
}
```

**Ответ ассистента**

Б-204
