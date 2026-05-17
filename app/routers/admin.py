from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from app.dependencies import get_storage, require_admin
from app.schemas import AdminStats, CurrentUser
from app.storage import TaskStorage

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStats)
def get_stats(
    _: Annotated[CurrentUser, Depends(require_admin)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> dict:
    return storage.stats()


@router.delete("/tasks/{task_id}", status_code=204)
def delete_any_task(
    task_id: int,
    _: Annotated[CurrentUser, Depends(require_admin)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Response:
    if not storage.delete_any(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
    return Response(status_code=204)
