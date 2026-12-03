from fastapi.testclient import TestClient

from app.api.dependencies import get_auth_service
from app.main import app
from app.services.auth import InvalidCredentialsError

class FakeAuthService:
    async def login(self, payload):
        raise InvalidCredentialsError()

def test_wrong_password_returns_401() -> None:
    app.dependency_overrides[get_auth_service] = lambda: FakeAuthService()
    try:
        client = TestClient(app)
        response = client.post(
            "/auth/login",
            json={"email": "user@example.com", "password": "wrong"},
        )
        assert response.status_code == 401
    finally:
        app.dependency_overrides.clear()