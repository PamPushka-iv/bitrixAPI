from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.routers import tasks
from app.integrations.bitrix24 import bitrix24

<span style="color: hsl(var(--primary)); font-weight: 500;">@asynccontextmanager</span>
async def lifespan(app: FastAPI):
    """
    Выполняется при старте и остановке приложения.
    """
    # При старте — можно инициализировать подключения
    # (HTTP-клиенты создаются лениво в bitrix24.py, поэтому здесь ничего не нужно)
    yield
    # При остановке — закрываем HTTP-клиент
    await bitrix24.close()

app = FastAPI(
    title="Bitrix24 Task Viewer",
    description="API для получения полных данных по задачам из Битрикс24",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(tasks.router)
