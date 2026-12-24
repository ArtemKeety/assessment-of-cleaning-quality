from datetime import datetime
from types import SimpleNamespace

import pytest
from httpx import ASGITransport, AsyncClient

from internal.router.report import router as report_router
from internal.shemas import Report, ReportPath
from test.utils.conftest import (
    AppFactory,
    FakeService,
    override_route_dependency,
    override_unnamed_dependencies,
)


REPORT_PREFIX = "/api/v1"


@pytest.fixture
def report_service():
    return SimpleNamespace()


@pytest.fixture
def app(report_service):
    factory = AppFactory(
        routers=report_router,
        service=FakeService(report=report_service),
    )
    application = factory.build()

    async def override_photos():
        return []

    async def override_rate_limit():
        return {"id": 42, "agent": "pytest-agent", "session": "sess-123"}

    override_route_dependency(application, f"{REPORT_PREFIX}/add", "POST", "photos", override_photos)
    override_unnamed_dependencies(application, f"{REPORT_PREFIX}/add", "POST", override_rate_limit)

    return application


@pytest.mark.asyncio
async def test_add_report_returns_created_report(app, report_service):
    sample_date = datetime(2025, 12, 13, 12, 0, 0)

    async def mock_add(flat_id, photos):
        assert flat_id == 7
        assert isinstance(photos, list)
        return Report(id=1, flat_id=7, preview="a.jpg", date=sample_date)

    report_service.add = mock_add

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(f"{REPORT_PREFIX}/add", data={"flat_id": "7"})

    assert response.status_code == 200, response.text
    assert response.json()["flat_id"] == 7
    assert response.json()["preview"] == "a.jpg"


@pytest.mark.asyncio
async def test_get_all_reports_returns_user_report_list(app, report_service):
    sample_date = datetime(2025, 12, 13, 12, 0, 0)

    async def mock_get_reports(user_id, pages):
        assert user_id == 42
        return [
            Report(id=1, flat_id=1, preview="p1.jpg", date=sample_date),
            Report(id=2, flat_id=2, preview="p2.jpg", date=sample_date),
        ]

    report_service.get_reports = mock_get_reports

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(f"{REPORT_PREFIX}/all")

    assert response.status_code == 200, response.text
    assert len(response.json()) == 2


@pytest.mark.asyncio
async def test_get_reports_by_flat_returns_flat_reports(app, report_service):
    sample_date = datetime(2025, 12, 13, 12, 0, 0)

    async def mock_get_an_flat(flat_id, pages):
        assert flat_id == 10
        return [Report(id=5, flat_id=10, preview="p.jpg", date=sample_date)]

    report_service.get_an_flat = mock_get_an_flat

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(f"{REPORT_PREFIX}/flat/10")

    assert response.status_code == 200, response.text
    assert response.json()[0]["flat_id"] == 10


@pytest.mark.asyncio
async def test_get_report_by_id_returns_report_parts(app, report_service):
    async def mock_get_current(report_id):
        assert report_id == 99
        return [
            ReportPath(id=1, report_id=99, info="kitchen", path="a.jpg"),
            ReportPath(id=2, report_id=99, info="bath", path="b.jpg"),
        ]

    report_service.get_current = mock_get_current

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(f"{REPORT_PREFIX}/99")

    assert response.status_code == 200, response.text
    assert response.json()[0]["path"] == "a.jpg"


@pytest.mark.asyncio
async def test_delete_report_returns_no_content(app, report_service):
    called = {}

    async def mock_delete_report(report_id):
        called["report_id"] = report_id

    report_service.delete_report = mock_delete_report

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.delete(f"{REPORT_PREFIX}/77")

    assert response.status_code == 204, response.text
    assert called["report_id"] == 77
