from fastapi import APIRouter, HTTPException
from app.schemas import TaskFullData
from app.integrations.bitrix24 import bitrix24

router = APIRouter(prefix="/api/v1/tasks", tags=["tasks"])

[router.get](workspace://router.get)("/{task_id}", response_model=TaskFullData)
async def get_task(task_id: int):
    """
    Получить все данные по задаче из Битрикс24.
    """
    try:
        task = await bitrix24.get_task_full(task_id)
        return task
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))
