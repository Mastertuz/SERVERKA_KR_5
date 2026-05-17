import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers.rooms import room_manager
from app.storage import reset_storage


@pytest.fixture(autouse=True)
def clear_state() -> None:
    reset_storage()
    room_manager.reset()
    yield
    reset_storage()
    room_manager.reset()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)
