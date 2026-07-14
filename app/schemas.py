from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from typing import Any

# --- Вспомогательные схемы ---

class ChecklistItem(BaseModel):
    id: Optional[int] = None
    title: str = ""
    is_complete: bool = False
    sort_index: int = 0

class TaskChange(BaseModel):
    field: str = ""
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    changed_by: str = ""
    changed_by_id: Optional[int] = None
    changed_at: str = ""

class TaskComment(BaseModel):
    id: Optional[int] = None
    author: str = ""
    author_id: Optional[int] = None
    text: str = ""
    created_at: str = ""

# --- Основная схема задачи ---

class TaskFullData(BaseModel):
    task_id: int
    title: str = ""
    description: str = ""
    status: str = ""
    priority: str = ""
    planned_finish_date: str = ""
    planned_effort: float = 0.0
    actual_effort: float = 0.0
    project: str = ""
    project_id: Optional[int] = None
    creator: str = ""
    creator_id: Optional[int] = None
    responsible: str = ""
    responsible_id: Optional[int] = None
    tags: list[str] = []
    parent_tasks: list[dict[str, Any]] = []
    results: str = ""
    checklist: list[ChecklistItem] = []
    history: list[TaskChange] = []
    comments: list[TaskComment] = []
