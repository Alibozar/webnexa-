"""FastAPI login endpoint tests with isolated database and throttle dependencies."""
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.api.routes import auth
from app.core.security import DUMMY_PASSWORD_HASH
from app.db import get_db
from app.main import app


class FakeResult:
    def __init__(self, user):
        self.user = user

    def scalar_one_or_none(self):
        return self.user


class FakeDB:
    def __init__(self, user):
        self.user = user

    async def execute(self, _statement):
        return FakeResult(self.user)


@pytest.fixture
def client():
    async def override_db():
        yield FakeDB(None)
    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def patch_auth(monkeypatch, user, *, blocked=False, password_valid=True):
    async def not_blocked(*_args):
        return blocked

    async def no_op(*_args):
        return None

    monkeypatch.setattr(auth, "is_login_blocked", not_blocked)
    monkeypatch.setattr(auth, "record_login_failure", no_op)
    monkeypatch.setattr(auth, "clear_login_failures", no_op)
    monkeypatch.setattr(auth, "verify_password", lambda *_args: password_valid)
    monkeypatch.setattr(auth, "create_access_token", lambda *_args: "test-access-token")
    monkeypatch.setattr(auth, "settings", SimpleNamespace(jwt_access_token_minutes=30))
    original_override = app.dependency_overrides[get_db]

    async def override_db():
        yield FakeDB(user)

    app.dependency_overrides[get_db] = override_db
    return original_override


def test_login_rejects_blocked_request(client, monkeypatch):
    patch_auth(monkeypatch, None, blocked=True)
    response = client.post("/api/v1/auth/token", data={"username": "sample", "password": "correct-password"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password"


def test_login_rejects_unknown_user(client, monkeypatch):
    patch_auth(monkeypatch, None)
    response = client.post("/api/v1/auth/token", data={"username": "missing", "password": "correct-password"})
    assert response.status_code == 401


def test_login_rejects_incorrect_password(client, monkeypatch):
    user = SimpleNamespace(id=uuid4(), username="sample", hashed_password="hash", is_active=True, role="owner")
    patch_auth(monkeypatch, user, password_valid=False)
    response = client.post("/api/v1/auth/token", data={"username": "sample", "password": "wrong-password"})
    assert response.status_code == 401


def test_login_rejects_inactive_user(client, monkeypatch):
    user = SimpleNamespace(id=uuid4(), username="sample", hashed_password="hash", is_active=False, role="owner")
    patch_auth(monkeypatch, user)
    response = client.post("/api/v1/auth/token", data={"username": "sample", "password": "correct-password"})
    assert response.status_code == 401


def test_login_returns_access_token(client, monkeypatch):
    user = SimpleNamespace(id=uuid4(), username="sample", hashed_password="hash", is_active=True, role="owner")
    patch_auth(monkeypatch, user)
    response = client.post("/api/v1/auth/token", data={"username": "sample", "password": "correct-password"})
    assert response.status_code == 200
    assert response.json() == {"access_token": "test-access-token", "token_type": "bearer", "expires_in": 1800}
