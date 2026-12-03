# Todo API

Асинхронный сервис задач: регистрация, JWT, список задач только своего пользователя, кэш списка в Redis и событие о новой задаче в RabbitMQ.

## Стек

- Python 3.12+
- FastAPI
- PostgreSQL 16, SQLAlchemy 2.0 (AsyncSession), Alembic
- Redis, RabbitMQ
- Pydantic v2
- Pytest
- Docker Compose

## Архитектура

```text
HTTP request
  → api/routers      (схема, код ответа)
  → Depends          (сессия, текущий пользователь, сервис)
  → services         (правила, commit, ошибки домена)
  → repositories     (SQL)
  → PostgreSQL

Список задач читается из Redis, если ключ tasks:{user_id} ещё жив.
Создание задачи после commit публикует событие task_created в RabbitMQ.
```

## Структура

```text
app/
  api/           # routers, dependencies
  core/          # settings, пароль, JWT
  db/            # Postgres, Redis, RabbitMQ
  models/        # SQLAlchemy ORM
  repositories/  # data access
  schemas/       # Pydantic schemas
  services/      # business logic
  workers/       # consumer очереди task_created
  main.py
frontend/        # страница входа и список задач
tests/
alembic/
docker-compose.yml
```

## Быстрый старт

### 1. Клонировать репозиторий

```bash
git clone https://github.com/IvanPoz98/todo-app-backend.git
cd todo-app-backend
```

### 2. Создать виртуальное окружение

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# Git Bash
source .venv/Scripts/activate
```

### 3. Установить зависимости

```bash
pip install -r requirements.txt
```

### 4. Настроить окружение

```bash
cp .env.example app/.env
```

При необходимости поправь значения в `app/.env`.

### 5. Поднять Postgres, Redis и RabbitMQ

```bash
docker compose up -d
```

Postgres с хоста доступен на порту `5439`. Redis — `6379`, RabbitMQ — `5672`, панель RabbitMQ — http://127.0.0.1:15672 (`guest` / `guest`).

### 6. Применить миграции

```bash
alembic upgrade head
```

### 7. Запустить API

```bash
uvicorn app.main:app --reload
```

- Swagger: http://127.0.0.1:8000/docs
- Страница: в другом терминале `python -m http.server 3000 --directory frontend`, затем http://localhost:3000

Задачи без заголовка `Authorization: Bearer <token>` не открываются. Токен выдают `POST /auth/register` и `POST /auth/login`.

С телефона в той же сети открой `http://<IP-компьютера>:3000`. Этот адрес добавь в `CORS_ORIGINS` в `app/.env` и запусти API так:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## API

| Метод | URL | Описание |
|------|-----|----------|
| POST | `/auth/register` | Регистрация, ответ 201 и токен. Занятая почта — 400 |
| POST | `/auth/login` | Вход. Неверные данные — 401 |
| GET | `/auth/me` | Текущий пользователь |
| GET | `/tasks` | Список задач текущего пользователя |
| POST | `/tasks` | Создать задачу |
| PATCH | `/tasks/{id}` | Обновить свою задачу. Чужая — 404 |
| DELETE | `/tasks/{id}` | Удалить свою задачу. Чужая — 404 |

Пример создания:

```json
{
  "title": "Изучить FastAPI",
  "description": "Слои, Depends, async SQLAlchemy"
}
```

## Тесты

```bash
pytest
```

## Воркер

```bash
python -m app.workers.consume_task_created
```

## Миграции

Изменение схемы БД только через Alembic:

```bash
alembic revision --autogenerate -m "short message"
alembic upgrade head
```

## Git-процесс

Работа идёт через feature-ветки и Pull Request в `main`:

```bash
git checkout main
git pull
git checkout -b feature/my-change
# ...code...
git add .
git commit -m "meaningful message"
git push -u origin feature/my-change
gh pr create
```
