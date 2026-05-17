USER_10 = {"X-User-Id": "10"}
USER_20 = {"X-User-Id": "20"}
ADMIN = {"X-User-Id": "1", "X-User-Role": "admin"}


def create_task(client, headers, title="Задача", status="todo", priority=3):
    return client.post(
        "/tasks",
        json={"title": title, "description": None, "status": status, "priority": priority},
        headers=headers,
    )


def test_users_me_returns_current_user(client):
    response = client.get("/users/me", headers=USER_10)

    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "user"}


def test_user_without_header_gets_401(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_regular_user_gets_403_for_admin_stats(client):
    response = client.get("/admin/stats", headers=USER_10)

    assert response.status_code == 403


def test_admin_gets_stats_for_all_tasks(client):
    create_task(client, USER_10, title="Todo one", status="todo")
    create_task(client, USER_20, title="Progress one", status="in_progress")
    create_task(client, USER_20, title="Done one", status="done")

    response = client.get("/admin/stats", headers=ADMIN)

    assert response.status_code == 200
    assert response.json() == {
        "total_tasks": 3,
        "by_status": {"todo": 1, "in_progress": 1, "done": 1},
    }


def test_regular_user_cannot_delete_foreign_task(client):
    task_id = create_task(client, USER_10).json()["id"]

    response = client.delete(f"/tasks/{task_id}", headers=USER_20)

    assert response.status_code == 404


def test_admin_can_delete_foreign_task(client):
    task_id = create_task(client, USER_10).json()["id"]

    response = client.delete(f"/admin/tasks/{task_id}", headers=ADMIN)
    get_response = client.get(f"/tasks/{task_id}", headers=USER_10)

    assert response.status_code == 204
    assert get_response.status_code == 404


def test_swagger_routes_are_grouped_by_tags(client):
    openapi = client.get("/openapi.json").json()
    tags_by_path = {
        (path, method): operation.get("tags", [])
        for path, methods in openapi["paths"].items()
        for method, operation in methods.items()
    }

    assert tags_by_path[("/tasks", "get")] == ["tasks"]
    assert tags_by_path[("/users/me", "get")] == ["users"]
    assert tags_by_path[("/admin/stats", "get")] == ["admin"]
