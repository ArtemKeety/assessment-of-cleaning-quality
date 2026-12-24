from types import SimpleNamespace

import pytest
import fastapi_babel.helpers as babel_helpers
from httpx import ASGITransport, AsyncClient

from internal.router import user_router
from internal.shemas import Session
from test.utils.conftest import AppFactory, FakeRedis, FakeService


USER_PREFIX = "/api/v1"


@pytest.fixture
def fake_redis():
    return FakeRedis()


@pytest.fixture
def user_service():
    return SimpleNamespace()


@pytest.fixture
def app(fake_redis, user_service):
    return AppFactory(
        routers=user_router,
        fake_redis=fake_redis,
        service=FakeService(user=user_service),
    ).build()


@pytest.fixture(autouse=True)
def disable_babel_context(monkeypatch):
    monkeypatch.setattr(babel_helpers, "_", lambda s: s)


@pytest.mark.asyncio
async def test_sign_up_sets_session_cookie_and_returns_session(app, user_service):
    async def mock_sign_up(r, agent, redis):
        return Session(session="new-session-abc")

    user_service.sign_up = mock_sign_up

    payload = {
        "login": "test@example.com",
        "password": "Qwerty123!",
        "confirm": "Qwerty123!",
    }

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(f"{USER_PREFIX}/sign-up", json=payload)

    assert response.status_code == 200, response.text
    assert response.json()["session"] == "new-session-abc"
    assert "session=new-session-abc" in response.headers.get("set-cookie", "")


@pytest.mark.asyncio
async def test_sign_in_sets_session_cookie_and_returns_session(app, user_service):
    async def mock_sign_in(u, agent, redis):
        return Session(session="login-session-xyz")

    user_service.sign_in = mock_sign_in

    payload = {
        "login": "test@example.com",
        "password": "Qwerty123!",
    }

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(f"{USER_PREFIX}/sign-in", json=payload)

    assert response.status_code == 200, response.text
    assert response.json()["session"] == "login-session-xyz"
    assert "session=login-session-xyz" in response.headers.get("set-cookie", "")


@pytest.mark.asyncio
async def test_logout_deletes_redis_session_and_clears_cookie(app, fake_redis):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(f"{USER_PREFIX}/logout")

    assert response.status_code == 200
    assert response.json() == {"message": "success"}
    assert "sess-123" in fake_redis.deleted_keys
    assert "session=" in response.headers.get("set-cookie", "")


@pytest.mark.asyncio
async def test_delete_user_deactivates_account_and_clears_session(app, fake_redis, user_service):
    called = {}

    async def mock_del_user(user_id):
        called["user_id"] = user_id

    user_service.del_user = mock_del_user

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.delete(f"{USER_PREFIX}/delete")

    assert response.status_code == 204, response.text
    assert called["user_id"] == 42
    assert "sess-123" in fake_redis.deleted_keys
    assert "session=" in response.headers.get("set-cookie", "")


@pytest.mark.asyncio
async def test_check_auth_returns_success_for_valid_session(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(f"{USER_PREFIX}/check-auth")

    assert response.status_code == 200
    assert response.json() == {"message": "success", "id": 42}
