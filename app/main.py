import os

from fastapi import FastAPI

from app.routers import admin, rooms, tasks, users

app = FastAPI(title="SERVERKA KR 5")

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(rooms.router)


@app.get("/health", tags=["health"])
def health() -> dict:
    return {"status": "ok", "env": os.getenv("APP_ENV", "local")}
