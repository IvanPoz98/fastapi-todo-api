from fastapi.testclient import TestClient

from app.api.dependencies import get_auth_service
from app.main import app
from app.services.auth import EmailAlreadyExistsError

class FakeAuthService:
    async def register(self, payload):
        raise EmailAlreadyExistsError()

def test_duplicate_email_returns_400() -> None:
    app.dependency_overrides[get_auth_service] = lambda: FakeAuthService()
    try:
        client = TestClient(app)
        response = client.post(
            "/auth/register",
            json={"email": "taken@example.com", "password": "secret"},
        )
        assert response.status_code == 400
    finally:
        app.dependency_overrides.clear()