from __future__ import annotations

from copy import deepcopy
from typing import Optional

from app.schemas import TaskCreate


class TaskStorage:
    def __init__(self) -> None:
        self._tasks: dict[int, dict] = {}
        self._next_id = 1

    def reset(self) -> None:
        self._tasks.clear()
        self._next_id = 1

    def create(self, task: TaskCreate, owner_id: int) -> dict:
        task_id = self._next_id
        self._next_id += 1
        task_data = {"id": task_id, **task.model_dump(), "owner_id": owner_id}
        self._tasks[task_id] = task_data
        return deepcopy(task_data)

    def list_for_user(
        self,
        owner_id: int,
        status: Optional[str] = None,
        min_priority: Optional[int] = None,
    ) -> list[dict]:
        tasks = [task for task in self._tasks.values() if task["owner_id"] == owner_id]
        if status is not None:
            tasks = [task for task in tasks if task["status"] == status]
        if min_priority is not None:
            tasks = [task for task in tasks if task["priority"] >= min_priority]
        return deepcopy(sorted(tasks, key=lambda task: task["id"]))

    def get_for_user(self, task_id: int, owner_id: int) -> Optional[dict]:
        task = self._tasks.get(task_id)
        if task is None or task["owner_id"] != owner_id:
            return None
        return deepcopy(task)

    def update_status_for_user(self, task_id: int, owner_id: int, status: str) -> Optional[dict]:
        task = self._tasks.get(task_id)
        if task is None or task["owner_id"] != owner_id:
            return None
        task["status"] = status
        return deepcopy(task)

    def delete_for_user(self, task_id: int, owner_id: int) -> bool:
        task = self._tasks.get(task_id)
        if task is None or task["owner_id"] != owner_id:
            return False
        del self._tasks[task_id]
        return True

    def delete_any(self, task_id: int) -> bool:
        return self._tasks.pop(task_id, None) is not None

    def stats(self) -> dict:
        by_status = {"todo": 0, "in_progress": 0, "done": 0}
        for task in self._tasks.values():
            by_status[task["status"]] += 1
        return {"total_tasks": len(self._tasks), "by_status": by_status}


task_storage = TaskStorage()


def reset_storage() -> None:
    task_storage.reset()
