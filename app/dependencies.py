from __future__ import annotations

from typing import Annotated, Optional

from fastapi import Depends, Header, HTTPException

from app.schemas import CurrentUser
from app.storage import TaskStorage, task_storage


def get_current_user(
    x_user_id: Annotated[Optional[str], Header(alias="X-User-Id")] = None,
    x_user_role: Annotated[str, Header(alias="X-User-Role")] = "user",
) -> CurrentUser:
    try:
        if x_user_id is None:
            raise ValueError
        user_id = int(x_user_id)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Invalid or missing X-User-Id") from exc

    return CurrentUser(id=user_id, role=x_user_role)


def require_admin(user: Annotated[CurrentUser, Depends(get_current_user)]) -> CurrentUser:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin role required")
    return user


def get_storage() -> TaskStorage:
    return task_storage
