from datetime import datetime

import pytest

from internal.middleware import CustomHTTPException
from internal.repository.postgres.report import ReportRepo
from internal.shemas import Report, ReportPath, Pagination


class FakePrepared:
    def __init__(self):
        self.calls = []

    async def fetchval(self, *args):
        self.calls.append(args)
        return True


class FakeConn:
    def __init__(self, *, fetchval_result=None, fetch_result=None, prepared=None):
        self._fetchval_result = fetchval_result
        self._fetch_result = fetch_result
        self._prepared = prepared or FakePrepared()
        self.fetchval_calls = []
        self.fetch_calls = []
        self.prepare_calls = []

    async def fetchval(self, query, *args):
        self.fetchval_calls.append((query, args))
        return self._fetchval_result

    async def fetch(self, query, *args):
        self.fetch_calls.append((query, args))
        return self._fetch_result

    async def prepare(self, query):
        self.prepare_calls.append(query)
        return self._prepared


@pytest.fixture(autouse=True)
def disable_babel(monkeypatch):
    import internal.repository.postgres.report as report_repo_module
    monkeypatch.setattr(report_repo_module, "_", lambda s: s)


@pytest.fixture
def pages():
    return Pagination(page=1, volume=10)


@pytest.fixture
def sample_date():
    return datetime(2025, 12, 13, 12, 0, 0)


@pytest.mark.asyncio
async def test_add_report_place_inserts_row_and_returns_id(sample_date):
    repo = ReportRepo(conn=FakeConn(fetchval_result=101))

    report_id = await repo.add_report_place(flat_id=7, path="prev.jpg", date=sample_date)

    assert report_id == 101
    query, args = repo.conn.fetchval_calls[0]
    assert "INSERT INTO report" in query
    assert args == (7, "prev.jpg", sample_date)


@pytest.mark.asyncio
async def test_add_report_place_raises_when_insert_returns_nothing(sample_date):
    repo = ReportRepo(conn=FakeConn(fetchval_result=None))

    with pytest.raises(CustomHTTPException) as exc:
        await repo.add_report_place(flat_id=7, path="prev.jpg", date=sample_date)

    assert exc.value.status_code == 501
    assert "Error adding report" in str(exc.value.detail)


@pytest.mark.asyncio
async def test_add_report_photo_raw_inserts_photo_count_times():
    prepared = FakePrepared()
    repo = ReportRepo(conn=FakeConn(prepared=prepared))

    await repo.add_report_photo_raw(
        report_id=10,
        info="kitchen",
        photo="a.jpg",
        count=3,
    )

    assert len(repo.conn.prepare_calls) == 1
    assert "insert into report_part" in repo.conn.prepare_calls[0].lower()
    assert prepared.calls == [
        (10, "kitchen", "a.jpg"),
        (10, "kitchen", "a.jpg"),
        (10, "kitchen", "a.jpg"),
    ]


@pytest.mark.asyncio
async def test_add_report_photo_raw_with_zero_count_skips_inserts():
    prepared = FakePrepared()
    repo = ReportRepo(conn=FakeConn(prepared=prepared))

    await repo.add_report_photo_raw(
        report_id=10,
        info="kitchen",
        photo="a.jpg",
        count=0,
    )

    assert len(repo.conn.prepare_calls) == 1
    assert prepared.calls == []


@pytest.mark.asyncio
async def test_del_report_runs_delete_query():
    repo = ReportRepo(conn=FakeConn(fetchval_result=77))

    await repo.del_report(report_id=77)

    query, args = repo.conn.fetchval_calls[0]
    assert "DELETE FROM report" in query
    assert args == (77,)


@pytest.mark.asyncio
async def test_get_reports_returns_user_reports(pages, sample_date):
    repo = ReportRepo(conn=FakeConn(fetch_result=[
        {"id": 1, "flat_id": 10, "preview": "p1.jpg", "date": sample_date},
        {"id": 2, "flat_id": 11, "preview": "p2.jpg", "date": sample_date},
    ]))

    result = await repo.get_reports(user_id=42, pages=pages)

    assert len(result) == 2
    assert isinstance(result[0], Report)
    assert result[0].flat_id == 10
    query, args = repo.conn.fetch_calls[0]
    assert "from report" in query.lower()
    assert args == (42, pages.volume, pages.offset)


@pytest.mark.asyncio
async def test_get_reports_returns_empty_list_when_no_rows(pages):
    repo = ReportRepo(conn=FakeConn(fetch_result=[]))

    result = await repo.get_reports(user_id=42, pages=pages)

    assert result == []


@pytest.mark.asyncio
async def test_get_an_flat_returns_reports_for_flat(pages, sample_date):
    repo = ReportRepo(conn=FakeConn(fetch_result=[
        {"id": 3, "flat_id": 10, "preview": "p3.jpg", "date": sample_date},
    ]))

    result = await repo.get_an_flat(flat_id=10, pages=pages)

    assert len(result) == 1
    assert isinstance(result[0], Report)
    assert result[0].flat_id == 10
    query, args = repo.conn.fetch_calls[0]
    assert "select * from report" in query.lower()
    assert args == (10, pages.volume, pages.offset)


@pytest.mark.asyncio
async def test_get_an_flat_raises_when_flat_has_no_reports(pages):
    repo = ReportRepo(conn=FakeConn(fetch_result=[]))

    with pytest.raises(CustomHTTPException) as exc:
        await repo.get_an_flat(flat_id=999, pages=pages)

    assert exc.value.status_code == 404
    assert "Report not found" in str(exc.value.detail)


@pytest.mark.asyncio
async def test_get_current_returns_report_parts():
    repo = ReportRepo(conn=FakeConn(fetch_result=[
        {"id": 1, "report_id": 10, "info": "kitchen", "path": "a.jpg"},
        {"id": 2, "report_id": 10, "info": "bath", "path": "b.jpg"},
    ]))

    result = await repo.get_current(report_id=10)

    assert len(result) == 2
    assert isinstance(result[0], ReportPath)
    assert result[0].path == "a.jpg"
    query, args = repo.conn.fetch_calls[0]
    assert "from report_part" in query.lower()
    assert args == (10,)


@pytest.mark.asyncio
async def test_get_current_raises_when_report_parts_missing():
    repo = ReportRepo(conn=FakeConn(fetch_result=[]))

    with pytest.raises(CustomHTTPException) as exc:
        await repo.get_current(report_id=999)

    assert exc.value.status_code == 404
    assert "Report not found" in str(exc.value.detail)
