USER_10 = {"X-User-Id": "10"}
USER_20 = {"X-User-Id": "20"}


def task_payload(**overrides):
    payload = {
        "title": "Подготовить тесты",
        "description": "Написать интеграционные тесты",
        "status": "todo",
        "priority": 4,
    }
    payload.update(overrides)
    return payload


def test_create_task_success(client):
    response = client.post("/tasks", json=task_payload(), headers=USER_10)

    assert response.status_code == 201
    assert response.json()["owner_id"] == 10
    assert response.json()["title"] == "Подготовить тесты"


def test_short_title_returns_422(client):
    response = client.post("/tasks", json=task_payload(title="ab"), headers=USER_10)

    assert response.status_code == 422


def test_missing_user_header_returns_401(client):
    response = client.get("/tasks")

    assert response.status_code == 401


def test_user_sees_only_own_tasks(client):
    client.post("/tasks", json=task_payload(title="Задача пользователя 10"), headers=USER_10)
    client.post("/tasks", json=task_payload(title="Задача пользователя 20"), headers=USER_20)

    response = client.get("/tasks", headers=USER_10)

    assert response.status_code == 200
    assert [task["owner_id"] for task in response.json()] == [10]


def test_filter_tasks_by_status_and_min_priority(client):
    client.post("/tasks", json=task_payload(title="Низкий приоритет", priority=2), headers=USER_10)
    client.post(
        "/tasks",
        json=task_payload(title="В работе высокий", status="in_progress", priority=5),
        headers=USER_10,
    )
    client.post(
        "/tasks",
        json=task_payload(title="Готово высокий", status="done", priority=5),
        headers=USER_10,
    )

    response = client.get("/tasks?status=in_progress&min_priority=4", headers=USER_10)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "В работе высокий"


def test_update_task_status_success(client):
    task_id = client.post("/tasks", json=task_payload(), headers=USER_10).json()["id"]

    response = client.patch(f"/tasks/{task_id}/status", json={"status": "done"}, headers=USER_10)

    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_get_foreign_or_missing_task_returns_404(client):
    task_id = client.post("/tasks", json=task_payload(), headers=USER_10).json()["id"]

    foreign_response = client.get(f"/tasks/{task_id}", headers=USER_20)
    missing_response = client.get("/tasks/999", headers=USER_10)

    assert foreign_response.status_code == 404
    assert missing_response.status_code == 404


def test_delete_task_success(client):
    task_id = client.post("/tasks", json=task_payload(), headers=USER_10).json()["id"]

    delete_response = client.delete(f"/tasks/{task_id}", headers=USER_10)
    get_response = client.get(f"/tasks/{task_id}", headers=USER_10)

    assert delete_response.status_code == 204
    assert get_response.status_code == 404
