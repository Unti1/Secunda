from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api import v1_router

app = FastAPI(
    title="Secunda API",
    description="""
REST API приложение для справочника Организаций, Зданий, Деятельности.

## Функционал

* **Организации** - Управление организациями с телефонами и видами деятельности
* **Здания** - Управление зданиями с географическими координатами  
* **Деятельности** - Управление иерархической структурой видов деятельности (до 3 уровней)

## Поиск

* Поиск организаций по названию
* Поиск по географическому радиусу
* Поиск по прямоугольной области
* Поиск по виду деятельности (с учетом иерархии)
* Фильтрация по зданию

## Аутентификация

Все запросы требуют API ключ в заголовке Authorization:
```
Authorization: Bearer {API_KEY}
```
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(v1_router)


@app.get("/", tags=["root"])
async def root():
    return {
        "message": "Secunda API - Справочник Организаций, Зданий, Деятельности",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health", tags=["health"])
async def health_check():
    return {"status": "healthy"}