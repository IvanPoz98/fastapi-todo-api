from fastapi.testclient import TestClient

from app.api.dependencies import get_current_user, get_task_service
from app.main import app
from app.services.tasks import TaskNotFoundError


class FakeUser:
    id = "user-1"


class FakeTaskService:
    async def delete_task(self, task_id, user_id):
        raise TaskNotFoundError()


def test_foreign_task_return_404() -> None:
    app.dependency_overrides[get_current_user] = lambda: FakeUser()
    app.dependency_overrides[get_task_service] = lambda: FakeTaskService()
    try:
        client = TestClient(app)
        response = client.delete("/tasks/foreign-task-id")
        assert response.status_code == 404
    finally:
        app.dependency_overrides.clear()