# Учёт сельскохозяйственной техники

Веб-приложение на FastAPI + PostgreSQL + Jinja2.

## Запуск

1. `pip install -r requirements.txt`
2. Создать БД PostgreSQL `agricultural_equipment_db`.
3. Скопировать `app/.env.example` в `app/.env` и указать свой `DATABASE_URL`.
4. Заполнить БД тестовыми данными: `python seed.py`
5. Запустить: `uvicorn app.main:app --reload` и открыть http://127.0.0.1:8000
6. Тесты: `pytest`

## Тестовые пользователи (создаются в seed.py)

| Логин | Пароль   | Роль  | Права                                   |
|-------|----------|-------|-----------------------------------------|
| admin | admin123 | admin | просмотр, создание/изменение/удаление, импорт CSV |
| user  | user123  | user  | только просмотр                         |

Новые пользователи, созданные через регистрацию, получают роль `user`.

## Структура

- `app/main.py` — приложение, подключение роутеров, обработчики ошибок (exception_handler)
- `app/routes/` — маршруты (auth, equipments, fuel_records, imports)
- `app/dependencies.py` — зависимости: текущий пользователь, проверка роли
- `app/auth.py` — регистрация, вход, cookie-сессии (хранятся в таблице `sessions`)
- `app/models/` — модели SQLAlchemy
- `app/schemas/` — pydantic-схемы для валидации
- `app/etl/` — обработка загруженных CSV (чтение → проверка → загрузка в БД)
- `templates/` — Jinja2-шаблоны (все наследуются от `base.html`)
- `app/static/style.css` — единственный файл стилей
- `seed.py` — наполнение БД тестовыми данными
- `tests/` — pytest-тесты
