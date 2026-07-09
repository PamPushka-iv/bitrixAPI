import httpx
from app.config import settings
from app.schemas import ChecklistItem, TaskChange, TaskComment, TaskFullData

class Bitrix24Client:
    """Асинхронный клиент для REST API Битрикс24 через Webhook."""

    def __init__(self) -> None:
        self.webhook_url: str = settings.bitrix24_webhook_url.rstrip("/")
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=30.0)
        return self._client

    async def _call(self, method: str, params: dict | None = None) -> dict:
        """Базовый вызов метода REST API."""
        client = await self._get_client()
        url = f"{self.webhook_url}/{method}"
        response = await client.post(url, json=params or {})
        response.raise_for_status()
        data = response.json()
        if "error" in data:
            raise RuntimeError(f"Bitrix24 API error: {data['error']}")
        return data.get("result", data)

    # ----------------------------------------------------------------
    # Основной публичный метод — собирает всё
    # ----------------------------------------------------------------

    async def get_task_full(self, task_id: int) -> TaskFullData:
        """
        Собрать полные данные по задаче:
        - основная информация (tasks.task.get)
        - чек-листы (task.checklistitem.getlist)
        - плановые/фактические трудозатраты (tasks.task.elapseditem.getlist)
        - проект (tasks.task.get + sonet_group.get)
        - история изменений (tasks.task.history.list)
        - комментарии (task.commentitem.getlist)
        - статус (task.stages.get)
        - теги (tasks.task.get)
        - родительские задачи (tasks.task.get)
        - результат (tasks.task.result.list)
        """
        # 1. Основная информация
        task_data = await self._call("tasks.task.get", {"taskId": task_id})
        task = task_data.get("task", {})

        # 2. Чек-листы
        checklist_raw = []
        try:
            checklist_raw = await self._call(
                "task.checklistitem.getlist",
                {"taskId": task_id}
            )
        except RuntimeError:
            pass  # чек-листов может не быть

        checklist = [
            ChecklistItem(
                id=item.get("ID"),
                title=item.get("TITLE", ""),
                is_complete=item.get("IS_COMPLETE") == "Y",
                sort_index=int(item.get("SORT_INDEX", 0)),
            )
            for item in checklist_raw
        ]

        # 3. Трудозатраты (плановые и фактические)
        elapsed_items = []
        try:
            elapsed_items = await self._call(
                "tasks.task.elapseditem.getlist",
                {"taskId": task_id}
            )
        except RuntimeError:
            pass

        # Плановые трудозатраты — из поля задачи
        planned_effort = float(task.get("TIME_ESTIMATE", 0) or 0)

        # Фактические трудозатраты — суммируем всё затраченное время
        actual_effort = sum(
            float(item.get("MINUTES", 0) or 0)
            for item in elapsed_items
        )

        # 4. Исполнитель
        responsible_id = None
        responsible_name = ""
        responsible_raw = task.get("responsible")
        if responsible_raw:
            responsible_id = int(responsible_raw.get("id", 0))
            responsible_name = (
                responsible_raw.get("name")
                or responsible_raw.get("title")
                or ""
            )

        # 5. Постановщик
        creator_id = None
        creator_name = ""
        creator_raw = task.get("creator")
        if creator_raw:
            creator_id = int(creator_raw.get("id", 0))
            creator_name = (
                creator_raw.get("name")
                or creator_raw.get("title")
                or ""
            )

        # 6. Проект
        project_name = ""
        project_id = None
        group_id = task.get("groupId")
        if group_id:
            try:
                group_data = await self._call(
                    "sonet_group.get",
                    {"FILTER": {"ID": int(group_id)}}
                )
                groups = group_data if isinstance(group_data, list) else []
                if groups:
                    project_name = groups[0].get("NAME", "")
                    project_id = int(groups[0].get("ID", 0))
            except (RuntimeError, ValueError):
                pass

        # 7. История изменений
        history = []
        try:
            history_data = await self._call(
                "tasks.task.history.list",
                {"taskId": task_id}
            )
            history = [
                TaskChange(
                    field=item.get("FIELD", ""),
                    old_value=item.get("FROM_VALUE"),
                    new_value=item.get("TO_VALUE"),
                    changed_by=(
                        item.get("USER", {}).get("NAME", "")
                        or item.get("USER", {}).get("LAST_NAME", "")
                    ),
                    changed_by_id=(
                        int(item.get("USER", {}).get("ID", 0))
                        if item.get("USER", {}).get("ID")
                        else None
                    ),
                    changed_at=item.get("CREATED_DATE", ""),
                )
                for item in history_data
            ]
        except RuntimeError:
            pass

        # 8. Комментарии
        comments = []
        try:
            comments_data = await self._call(
                "task.commentitem.getlist",
                {"taskId": task_id}
            )
            comments = [
                TaskComment(
                    id=item.get("ID"),
                    author=(
                        item.get("AUTHOR_NAME", "")
                        or item.get("AUTHOR", "")
                    ),
                    author_id=(
                        int(item.get("AUTHOR_ID", 0))
                        if item.get("AUTHOR_ID")
                        else None
                    ),
                    text=item.get("POST_MESSAGE_HTML", "") or item.get("POST_MESSAGE", ""),
                    created_at=item.get("CREATED_DATE", ""),
                )
                for item in comments_data
            ]
        except RuntimeError:
            pass

        # 9. Статус (через stages.get)
        status_name = task.get("status", "")
        status_id = task.get("statusId") or task.get("status")
        if status_id:
            try:
                stages_data = await self._call(
                    "task.stages.get",
                    {"entityId": status_id}
                )
                if isinstance(stages_data, list) and stages_data:
                    status_name = stages_data[0].get("TITLE", status_name)
            except RuntimeError:
                pass

        # 10. Теги
        tags = []
        tags_raw = task.get("tags", [])
        if isinstance(tags_raw, list):
            tags = [t.get("title", t.get("name", str(t))) if isinstance(t, dict) else str(t) for t in tags_raw]

        # 11. Родительские задачи
        parent_tasks = []
        parent_id = task.get("parentId")
        if parent_id:
            try:
                parent_data = await self._call(
                    "tasks.task.get",
                    {"taskId": int(parent_id)}
                )
                parent_task = parent_data.get("task", {})
                parent_tasks.append({
                    "id": parent_id,
                    "title": parent_task.get("title", ""),
                })
            except (RuntimeError, ValueError):
                parent_tasks.append({"id": parent_id, "title": "недоступна"})

        # 12. Результат задачи
        task_result = ""
        try:
            result_data = await self._call(
                "tasks.task.result.list",
                {"taskId": task_id}
            )
            if isinstance(result_data, list) and result_data:
                task_result = result_data[0].get("TEXT", "")
        except RuntimeError:
            pass

        # 13. Плановая дата завершения
        planned_finish = task.get("deadline", "")

        return TaskFullData(
            task_id=task_id,
            title=task.get("title", ""),
            description=task.get("description", ""),
            status=status_name,
            priority=str(task.get("priority", "")),
            planned_finish_date=planned_finish,
            planned_effort=planned_effort,
            actual_effort=actual_effort,
            project=project_name,
            project_id=project_id,
            creator=creator_name,
            creator_id=creator_id,
            responsible=responsible_name,
            responsible_id=responsible_id,
            tags=tags,
            parent_tasks=parent_tasks,
            results=task_result,
            checklist=checklist,
            history=history,
            comments=comments,
        )

    async def close(self) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None

bitrix24 = Bitrix24Client()
