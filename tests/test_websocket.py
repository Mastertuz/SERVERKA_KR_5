from starlette.websockets import WebSocketDisconnect


def receive_join(websocket):
    event = websocket.receive_json()
    assert event["type"] == "join"
    return event


def test_connect_to_room_with_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        event = receive_join(websocket)

    assert event["username"] == "alice"
    assert event["room_id"] == "python"


def test_missing_username_closes_with_policy_violation(client):
    try:
        with client.websocket_connect("/ws/rooms/python?username=   "):
            raise AssertionError("Connection should be closed")
    except WebSocketDisconnect as exc:
        assert exc.code == 1008


def test_send_message_and_receive_response(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        receive_join(websocket)
        websocket.send_json({"type": "message", "text": "Всем привет"})

        event = websocket.receive_json()

    assert event == {
        "type": "message",
        "room_id": "python",
        "username": "alice",
        "text": "Всем привет",
    }


def test_two_clients_in_same_room_receive_same_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        receive_join(alice)
        with client.websocket_connect("/ws/rooms/python?username=bob") as bob:
            bob_join = receive_join(alice)
            receive_join(bob)
            alice.send_json({"type": "message", "text": "Общее сообщение"})

            alice_event = alice.receive_json()
            bob_event = bob.receive_json()

    assert bob_join["username"] == "bob"
    assert alice_event == bob_event
    assert alice_event["text"] == "Общее сообщение"


def test_users_from_different_rooms_do_not_receive_foreign_messages(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        receive_join(alice)
        with client.websocket_connect("/ws/rooms/js?username=bob") as bob:
            receive_join(bob)
            alice.send_json({"type": "message", "text": "Только Python"})
            alice_event = alice.receive_json()
            users_response = client.get("/rooms/js/users")

    assert alice_event["room_id"] == "python"
    assert users_response.json() == {"room_id": "js", "users": ["bob"]}


def test_long_message_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        receive_join(websocket)
        websocket.send_json({"type": "message", "text": "x" * 301})

        event = websocket.receive_json()

    assert event == {"type": "error", "detail": "Message is too long"}


def test_disconnected_user_is_removed_from_room(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        receive_join(websocket)
        assert client.get("/rooms/python/users").json()["users"] == ["alice"]

    assert client.get("/rooms/python/users").json()["users"] == []
