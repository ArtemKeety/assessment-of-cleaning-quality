from types import SimpleNamespace

import pytest
from httpx import ASGITransport, AsyncClient

from internal.router.flat import router as flat_router
from internal.shemas import Flat, FullFlat
from test.utils.conftest import (
    AppFactory,
    FakeService,
    override_route_dependency,
)


FLAT_PREFIX = "/api/v1"


@pytest.fixture
def flat_service():
    return SimpleNamespace()


@pytest.fixture
def app(flat_service):
    factory = AppFactory(
        routers=flat_router,
        service=FakeService(flat=flat_service),
    )
    application = factory.build()

    async def override_photos():
        return []

    async def override_rate_limit():
        return {"id": 42, "agent": "pytest-agent", "session": "sess-123"}

    override_route_dependency(application, f"{FLAT_PREFIX}/add", "POST", "photos", override_photos)
    override_route_dependency(application, f"{FLAT_PREFIX}/add", "POST", "user_data", override_rate_limit)

    return application


@pytest.mark.asyncio
async def test_add_flat_returns_created_flat(app, flat_service):
    async def mock_add(name, user_id, photos):
        assert name == "My flat"
        assert user_id == 42
        assert isinstance(photos, list)
        return Flat(id=1, name="My flat", preview="preview.jpg")

    flat_service.add = mock_add

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(f"{FLAT_PREFIX}/add", data={"name": "My flat"})

    assert response.status_code == 200, response.text
    assert response.json()["name"] == "My flat"
    assert response.json()["preview"] == "preview.jpg"


@pytest.mark.asyncio
async def test_get_flats_returns_user_flat_list(app, flat_service):
    async def mock_all(user_id, pages):
        assert user_id == 42
        return [
            Flat(id=1, name="A", preview="a.jpg"),
            Flat(id=2, name="B", preview="b.jpg"),
        ]

    flat_service.all = mock_all

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(f"{FLAT_PREFIX}/all")

    assert response.status_code == 200, response.text
    data = response.json()
    assert len(data) == 2
    assert data[0]["name"] == "A"


@pytest.mark.asyncio
async def test_get_flat_by_id_returns_photo_list(app, flat_service):
    async def mock_get_id(flat_id):
        assert flat_id == 10
        return [FullFlat(id=10, path="1.jpg")]

    flat_service.get_id = mock_get_id

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(f"{FLAT_PREFIX}/10")

    assert response.status_code == 200, response.text
    assert response.json()[0]["id"] == 10
    assert response.json()[0]["path"] == "1.jpg"


@pytest.mark.asyncio
async def test_delete_flat_returns_no_content(app, flat_service):
    called = {}

    async def mock_delete(flat_id):
        called["flat_id"] = flat_id

    flat_service.delete = mock_delete

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.delete(f"{FLAT_PREFIX}/10")

    assert response.status_code == 204, response.text
    assert called["flat_id"] == 10
