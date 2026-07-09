from pydantic import BaseModel

class ChecklistItem(BaseModel):
    """Один пункт чек-листа."""
    id: int | None = None
    title: str = ""
    is_complete: bool = False
    sort_index: int = 0

class TaskChange(BaseModel):
    """Одна запись из истории изменений задачи."""
    field: str = ""
    old_value: str | None = None
    new_value: str | None = None
    changed_by: str = ""        # имя пользователя
    changed_by_id: int | None = None
    changed_at: str = ""        # дата в ISO-формате

class TaskComment(BaseModel):
    """Комментарий к задаче."""
    id: int | None = None
    author: str = ""
    author_id: int | None = None
    text: str = ""
    created_at: str = ""

class TaskFullData(BaseModel):
    """Полные данные по задаче — ответ нашего API."""
    task_id: int

    # Основные поля
    title: str = ""
    description: str = ""
    status: str = ""
    priority: str = ""
    planned_finish_date: str = ""

    # Трудозатраты
    planned_effort: float = 0.0
    actual_effort: float = 0.0

    # Связи
    project: str = ""
    project_id: int | None = None
    creator: str = ""
    creator_id: int | None = None
    responsible: str = ""
    responsible_id: int | None = None
    tags: list[str] = []
    parent_tasks: list[dict] = []       # [{id, title}]
    results: str = ""

    # Вложенные списки
    checklist: list[ChecklistItem] = []
    history: list[TaskChange] = []
    comments: list[TaskComment] = []