from __future__ import annotations

from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response

from app.dependencies import get_current_user, get_storage
from app.schemas import CurrentUser, TaskCreate, TaskOut, TaskStatus, TaskStatusUpdate
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskOut, status_code=201)
def create_task(
    task: TaskCreate,
    user: Annotated[CurrentUser, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> dict:
    return storage.create(task, owner_id=user.id)


@router.get("", response_model=list[TaskOut])
def list_tasks(
    user: Annotated[CurrentUser, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
    status: Optional[TaskStatus] = None,
    min_priority: Annotated[Optional[int], Query(ge=1, le=5)] = None,
) -> list[dict]:
    return storage.list_for_user(user.id, status=status, min_priority=min_priority)


@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    user: Annotated[CurrentUser, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> dict:
    task = storage.get_for_user(task_id, user.id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=TaskOut)
def update_task_status(
    task_id: int,
    status_update: TaskStatusUpdate,
    user: Annotated[CurrentUser, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> dict:
    task = storage.update_status_for_user(task_id, user.id, status_update.status)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    user: Annotated[CurrentUser, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Response:
    if not storage.delete_for_user(task_id, user.id):
        raise HTTPException(status_code=404, detail="Task not found")
    return Response(status_code=204)
