# SERVERKA_KR_5

Контрольная работа №5 по дисциплине «Технологии разработки серверных приложений».

## Что реализовано

- REST API задач на FastAPI и Pydantic.
- Проверка пользователя через заголовки `X-User-Id` и `X-User-Role`.
- Модульная структура с `APIRouter`, зависимостями и in-memory хранилищем.
- Админские маршруты со статистикой и удалением любой задачи.
- WebSocket-комнаты для обмена сообщениями.
- Интеграционные тесты через `pytest`, `TestClient` и `websocket_connect`.
- Dockerfile и `docker-compose.yml` для запуска приложения в контейнере.

## Структура

```text
app/
  __init__.py
  main.py
  dependencies.py
  schemas.py
  storage.py
  routers/
    __init__.py
    tasks.py
    users.py
    admin.py
    rooms.py
tests/
  conftest.py
  test_tasks.py
  test_websocket.py
  test_dependencies_and_routing.py
  test_health.py
```

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## Тесты

```bash
pytest
```

## Docker

```bash
docker compose up --build
```

Проверка после запуска:

```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
```

Для пустого списка задач API вернёт:

```json
[]
```

Проверка состояния:

```bash
curl http://localhost:8000/health
```

В Docker ожидаемый ответ:

```json
{
  "status": "ok",
  "env": "docker"
}
```

## Примеры запросов

Создать задачу:

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 10" \
  -d '{"title":"Подготовить тесты","description":"Написать интеграционные тесты","status":"todo","priority":4}'
```

Получить задачи текущего пользователя:

```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
```

Получить статистику администратора:

```bash
curl http://localhost:8000/admin/stats \
  -H "X-User-Id: 1" \
  -H "X-User-Role: admin"
```

WebSocket-комната:

```text
ws://localhost:8000/ws/rooms/python?username=alice
```
