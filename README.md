# ДЗ 5. MCP

[Отчёт](report.md) · [Условие](https://github.com/Nikfilk2030/missing_semester_hse_cs/tree/main/2026/amcs/year_1/hw_5)

Сервер ищет аудиторию по идентификатору клуба в [расписании](starter/schedule.json). Регистр важен. Для `orbit` ответом будет `Б-204`, для `ORBIT` — `Клуб не найден`.

## Запуск

В первом терминале запускаем тесты и сервер из корня репозитория.

```bash
cd starter
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python server.py --host 127.0.0.1 --port 8000
```

Во втором терминале проверяем поиск для обоих вариантов написания.

```bash
python3 client.py lookup
```

## Docker и Qwen

Сначала нужно остановить локальный сервер, чтобы освободить порт 8000. Затем запускаем контейнеры и клиент из корня репозитория.

```bash
docker build -t club-mcp starter
docker run --rm -d --name clubs -p 127.0.0.1:8000:8000 club-mcp
docker run --rm -d --name ollama -p 127.0.0.1:11435:11434 ollama/ollama
docker exec ollama ollama pull qwen3:4b
python3 client.py chat
docker stop clubs ollama
```

Все шаги, включая проверку исходного сервера с одним `ping`, можно повторить через [GitHub Actions](.github/workflows/check.yml).
