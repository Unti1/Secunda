# Secunda - REST API приложение

REST API приложение для справочника Организаций, Зданий, Деятельности.

## Описание

Приложение предоставляет API для управления:
- **Организациями** - с названием, телефонами, привязкой к зданию и видам деятельности
- **Зданиями** - с адресом и географическими координатами  
- **Деятельностью** - иерархическая структура до 3 уровней вложенности

## Технологический стек

- **FastAPI** - веб-фреймворк
- **Pydantic** - валидация данных
- **SQLAlchemy** - ORM
- **Alembic** - миграции БД
- **Poetry** - управление зависимостями
- **SQLite** - база данных (можно заменить на PostgreSQL)
- **Docker** - контейнеризация

## Функционал API

### Организации
- ✅ Список всех организаций в конкретном здании
- ✅ Список организаций по виду деятельности (с учетом иерархии)
- ✅ Поиск в радиусе от точки на карте
- ✅ Поиск в прямоугольной области
- ✅ Информация об организации по ID
- ✅ Поиск по названию организации
- ✅ Создание новой организации

### Здания
- ✅ Список всех зданий
- ✅ Информация о здании по ID
- ✅ Создание нового здания

### Деятельность
- ✅ Список всех видов деятельности
- ✅ Получение дерева деятельности
- ✅ Создание нового вида деятельности (с ограничением 3 уровня)

## Быстрый старт

### Локальная установка

1. **Клонируйте репозиторий**
   ```bash
   git clone <repo-url>
   cd secunda
   ```

2. **Установите зависимости**
   ```bash
   poetry install
   ```

3. **Настройте переменные окружения**
   ```bash
   cp .env.example .env
   # Отредактируйте .env при необходимости
   ```

4. **Создайте БД и запустите миграции**
   ```bash
   poetry run alembic upgrade head
   ```

5. **Заполните тестовыми данными**
   ```bash
   poetry run python populate_test_data.py
   ```

6. **Запустите сервер**
   ```bash
   poetry run uvicorn app.main:app --reload
   ```

### Docker

1. **Сборка и запуск**
   ```bash
   docker-compose up --build
   ```

2. **Только запуск (если уже собирали)**
   ```bash
   docker-compose up
   ```

## API Документация

После запуска приложения документация доступна по адресам:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Аутентификация

Все API методы требуют статический API ключ в заголовке:
```
Authorization: Bearer your-static-api-key-here
```

По умолчанию: `your-static-api-key-here` (настраивается в `.env`)

## Примеры использования API

### Получить все организации
```bash
curl -H "Authorization: Bearer your-static-api-key-here" \
     http://localhost:8000/api/v1/organizations/
```

### Поиск организаций по названию
```bash
curl -X POST \
     -H "Authorization: Bearer your-static-api-key-here" \
     -H "Content-Type: application/json" \
     http://localhost:8000/api/v1/organizations/search/name?name=Рога
```

### Поиск в радиусе
```bash
curl -X POST \
     -H "Authorization: Bearer your-static-api-key-here" \
     -H "Content-Type: application/json" \
     -d '{
       "latitude": 55.7558,
       "longitude": 37.6173,
       "radius_km": 10
     }' \
     http://localhost:8000/api/v1/organizations/search/radius
```

### Создание организации
```bash
curl -X POST \
     -H "Authorization: Bearer your-static-api-key-here" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Новая Компания",
       "building_id": 1,
       "phone_numbers": ["8-800-555-35-35"],
       "activity_ids": [1, 2]
     }' \
     http://localhost:8000/api/v1/organizations/
```

## Структура проекта

```
secunda/
├── app/
│   ├── api/              # API роутеры
│   │   ├── organizations.py
│   │   ├── buildings.py
│   │   └── activities.py
│   ├── core/             # Основные настройки
│   │   ├── config.py
│   │   └── security.py
│   ├── crud/             # CRUD операции
│   │   └── crud.py
│   ├── db/               # База данных
│   │   └── database.py
│   ├── models/           # SQLAlchemy модели
│   │   └── models.py
│   ├── schemas/          # Pydantic схемы
│   │   └── schemas.py
│   └── main.py           # FastAPI приложение
├── alembic/              # Миграции БД
├── populate_test_data.py # Скрипт тестовых данных
├── pyproject.toml        # Poetry конфигурация
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Тестовые данные

После запуска `populate_test_data.py` создается:
- 5 зданий в разных городах
- Иерархия деятельности (Еда > Мясная/Молочная продукция, Автомобили > Грузовые/Легковые > Запчасти/Аксессуары)
- 6 организаций с разными видами деятельности
- Телефонные номера

## Разработка

### Создание новых миграций
```bash
poetry run alembic revision --autogenerate -m "Description"
poetry run alembic upgrade head
```

### Форматирование кода
```bash
poetry run black app/
poetry run isort app/
```

### Запуск тестов
```bash
poetry run pytest
```

## Переход на PostgreSQL

Для использования PostgreSQL:

1. Установите зависимости:
   ```bash
   poetry add psycopg2-binary geoalchemy2
   ```

2. Обновите `.env`:
   ```
   DATABASE_URL=postgresql://user:password@localhost:5432/secunda
   ```

3. Раскомментируйте секцию PostgreSQL в `docker-compose.yml`

## Лицензия

MIT License