# Smart Tasks API

REST-сервис на FastAPI для управления проектами, задачами и комментариями. Проект помогает небольшой команде планировать работу и автоматически рекомендовать исполнителя для новой задачи по уровню навыков и текущей загрузке.

## Автор

Enikeev Askar

## Что реализовано

- FastAPI REST API с документацией Swagger по адресу `/docs`.
- Реляционная SQLite база данных, файл создается автоматически при запуске.
- 4 связанные таблицы: `users`, `projects`, `tasks`, `comments`.
- CRUD для пользователей, проектов, задач и комментариев.
- Регистрация, вход и защищенные эндпоинты через Bearer-токен.
- Pydantic-валидация email, пароля, ролей, статусов, сложности и оценок времени.
- Алгоритмический эндпоинт `/tasks/recommend-assignee`, который ранжирует кандидатов по навыкам, загрузке и роли.
- Автоматические тесты на FastAPI `TestClient`.
- Конфигурация pylint через `pyproject.toml` и отчет `pylint.txt`.

## Быстрый запуск

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

После запуска откройте:

- Swagger UI: http://127.0.0.1:8000/docs
- Healthcheck: http://127.0.0.1:8000/health

## Запуск через Docker Compose

```bash
docker compose up --build
```

Сервис будет доступен на http://127.0.0.1:8000.

## Тесты и качество кода

```bash
pytest --cov=app --cov-report=term-missing
pylint app > pylint.txt
```

## Основные эндпоинты

### Аутентификация

- `POST /auth/register` — регистрация пользователя.
- `POST /auth/login` — вход и получение токена.
- `GET /auth/me` — текущий пользователь, нужен токен.

### Пользователи

- `GET /users/` — список пользователей, только manager.
- `GET /users/{user_id}` — пользователь по id, только manager.
- `PATCH /users/{user_id}` — обновление пользователя, только manager.
- `DELETE /users/{user_id}` — удаление пользователя, только manager.

### Проекты

- `POST /projects/` — создать проект.
- `GET /projects/` — список проектов.
- `GET /projects/{project_id}` — проект по id.
- `PATCH /projects/{project_id}` — обновить проект.
- `DELETE /projects/{project_id}` — удалить проект.

### Задачи

- `POST /tasks/` — создать задачу.
- `GET /tasks/` — список задач с фильтрами `project_id` и `status_filter`.
- `GET /tasks/{task_id}` — задача по id.
- `PATCH /tasks/{task_id}` — обновить задачу.
- `DELETE /tasks/{task_id}` — удалить задачу.
- `POST /tasks/recommend-assignee` — рекомендация исполнителя.

### Комментарии

- `POST /comments/` — создать комментарий.
- `GET /comments/` — список комментариев, можно фильтровать по `task_id`.
- `GET /comments/{comment_id}` — комментарий по id.
- `PATCH /comments/{comment_id}` — обновить комментарий.
- `DELETE /comments/{comment_id}` — удалить комментарий.

## Пример сценария для демонстрации

1. Зарегистрировать менеджера через `/auth/register`:

```json
{
  "email": "manager@example.com",
  "full_name": "Main Manager",
  "password": "Password1",
  "role": "manager",
  "skill_level": 8
}
```

2. Получить токен через `/auth/login`.
3. Нажать `Authorize` в Swagger и вставить токен в формате `Bearer <token>`.
4. Создать проект через `/projects/`.
5. Создать нескольких пользователей-разработчиков.
6. Создать задачу через `/tasks/`.
7. Вызвать `/tasks/recommend-assignee`:

```json
{
  "task_id": 1,
  "candidate_ids": [2, 3]
}
```

Ответ содержит лучшего кандидата и объяснение расчета.

## Алгоритмическая бизнес-логика

Эндпоинт `/tasks/recommend-assignee` считает рейтинг для каждого кандидата:

- сравнивает уровень навыка кандидата со сложностью задачи;
- считает активную загрузку в часах по незавершенным задачам;
- добавляет небольшой бонус подходящим ролям;
- возвращает ранжированный список кандидатов и объяснение score.

Это не CRUD-операция: сервис анализирует состояние БД и принимает решение по нескольким факторам.

## Структура проекта

```text
app/
  main.py
  database.py
  models.py
  schemas.py
  security.py
  dependencies.py
  crud.py
  business.py
  routers/
    auth.py
    users.py
    projects.py
    tasks.py
    comments.py
tests/
  conftest.py
  test_api.py
requirements.txt
docker-compose.yml
Dockerfile
pyproject.toml
pylint.txt
```

## Что показать в видеопрезентации

1. Задача: сервис помогает команде управлять проектами и назначать задачи.
2. Функциональность: Swagger, регистрация, логин, создание проекта, задачи, комментария, рекомендация исполнителя.
3. Техническое решение: файл `app/business.py`, функция `recommend_assignee`.
4. Формальные требования: запуск `pylint app > pylint.txt` и содержимое `pylint.txt`.
